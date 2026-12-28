"""Breaks copies on purpose and checks that the tool notices. Run: python -m unittest -v"""
import contextlib
import errno
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import verified_copy as vc


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.src = os.path.join(self.tmp.name, "source")
        self.dst = os.path.join(self.tmp.name, "dest")
        for name, data in {"a.txt": b"hello", "empty.bin": b"", "photos/ñandú 日本.jpg": b"x" * 3000000,
                           "photos/2020/b.jpg": b"b" * 70000}.items():
            self.put(self.src, name, data)
        os.makedirs(os.path.join(self.src, "empty folder"))

    def put(self, root, name, data):
        path = vc.long_path(os.path.join(root, *name.split("/")))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
        return path

    def get(self, root, name):
        with open(vc.long_path(os.path.join(root, *name.split("/"))), "rb") as f:
            return f.read()

    def run_tool(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = vc.main(list(args))
        self.text = out.getvalue()
        return code

    def copy(self):
        return self.run_tool("copy", self.src, self.dst)

    def verify(self):
        return self.run_tool("verify", self.dst)

    def tree(self, root):
        found = {}
        for d, _, names in os.walk(root):
            for n in names:
                p = os.path.join(d, n)
                with open(p, "rb") as f:
                    found[os.path.relpath(p, root)] = (hashlib.sha256(f.read()).hexdigest(), os.stat(p).st_mtime_ns)
        return found


class Tests(Base):
    def test_good_copy_and_source_untouched(self):
        before = self.tree(self.src)
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)
        self.assertIn("VERIFIED: every copied file", self.text)
        self.assertEqual(before, self.tree(self.src))
        copied = {k: v[0] for k, v in self.tree(self.dst).items() if not k.startswith(vc.OURS)}
        self.assertEqual({k: v[0] for k, v in before.items()}, copied)
        self.assertTrue(os.path.isdir(os.path.join(self.dst, "empty folder")))

    def test_second_run_copies_nothing(self):
        self.copy()
        with mock.patch.object(vc, "copy_one", side_effect=AssertionError):
            self.assertEqual(self.copy(), 0)
        self.assertIn("To do: 0", self.text)

    def test_one_changed_byte_is_found_and_repaired_without_deleting(self):
        self.copy()
        self.put(self.dst, "photos/2020/b.jpg", b"b" * 69999 + b"c")
        self.assertEqual(self.verify(), 1)
        self.assertIn("DAMAGED | photos/2020/b.jpg", self.text)
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)
        aside = self.tree(os.path.join(self.dst, vc.OURS, "set-aside"))
        self.assertEqual([v[0] for v in aside.values()], [hashlib.sha256(b"b" * 69999 + b"c").hexdigest()])

    def test_missing_file(self):
        self.copy()
        os.remove(os.path.join(self.dst, "a.txt"))
        self.assertEqual(self.verify(), 1)
        self.assertIn("MISSING | a.txt", self.text)
        self.copy()
        self.assertEqual(self.verify(), 0)

    def test_existing_file_is_never_overwritten(self):
        self.put(self.dst, "a.txt", b"mine!")
        self.assertEqual(self.copy(), 1)
        self.assertEqual(self.get(self.dst, "a.txt"), b"mine!")
        self.assertEqual(self.verify(), 1)

    def test_identical_existing_file_is_accepted(self):
        self.put(self.dst, "a.txt", b"hello")
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)

    def test_source_changed_later_keeps_old_copy_and_says_so(self):
        self.copy()
        self.put(self.src, "a.txt", b"new text")
        self.assertEqual(self.copy(), 1)
        self.assertEqual(self.get(self.dst, "a.txt"), b"hello")

    def test_unreadable_file_is_reported_and_the_rest_is_copied(self):
        real = open

        def fake(path, *a, **k):
            if str(path).startswith(vc.long_path(self.src)) and str(path).endswith("b.jpg"):
                raise OSError(errno.EIO, "read error")
            return real(path, *a, **k)
        with mock.patch("builtins.open", fake):
            self.assertEqual(self.copy(), 1)
        self.assertEqual(self.verify(), 1)
        self.assertIn("CANNOT READ | photos/2020/b.jpg", self.text)
        self.assertEqual(self.get(self.dst, "a.txt"), b"hello")
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)

    def test_full_disk_stops_and_resumes(self):
        with mock.patch.object(vc.os, "fsync", side_effect=[None, OSError(errno.ENOSPC, "full")] + [None] * 9):
            self.assertEqual(self.copy(), 2)
        self.assertIn("full", self.text)
        self.assertEqual(self.verify(), 1)
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)

    def test_not_enough_space_stops_before_copying(self):
        with mock.patch.object(vc.shutil, "disk_usage", return_value=mock.Mock(free=1000)):
            self.assertEqual(self.copy(), 2)
        self.assertFalse(os.path.exists(os.path.join(self.dst, "a.txt")))

    def test_interrupted_copy_is_not_verified_and_resumes(self):
        real, calls = vc.copy_one, []

        def fake(*a):
            calls.append(1)
            if len(calls) == 3:
                raise KeyboardInterrupt
            return real(*a)
        with mock.patch.object(vc, "copy_one", fake):
            self.assertEqual(self.copy(), 2)
        self.assertEqual(self.verify(), 1)
        self.assertIn("COPY NOT FINISHED", self.text)
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)

    def test_cut_record_line(self):
        self.copy()
        path = os.path.join(self.dst, vc.OURS, "files.jsonl")
        with open(path, "rb+") as f:
            f.truncate(os.path.getsize(path) - 20)
        self.assertEqual(self.verify(), 1)
        self.assertIn("NEVER COPIED", self.text)
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)

    def test_empty_or_missing_source(self):
        self.assertEqual(self.run_tool("copy", os.path.join(self.tmp.name, "no"), self.dst), 2)
        empty = os.path.join(self.tmp.name, "unplugged")
        os.makedirs(empty)
        self.assertEqual(self.run_tool("copy", empty, self.dst), 2)

    def test_one_inside_the_other_is_refused(self):
        self.assertEqual(self.run_tool("copy", self.src, os.path.join(self.src, "x")), 2)
        self.assertEqual(self.run_tool("copy", self.src, self.tmp.name), 2)
        self.assertEqual(self.run_tool("copy", self.src, self.src), 2)

    def test_folder_that_is_not_a_copy(self):
        self.assertEqual(self.run_tool("verify", self.src), 2)

    def test_very_long_path(self):
        name = "/".join(["d" * 60] * 6) + "/end.txt"
        self.put(self.src, name, b"deep")
        self.addCleanup(self.clean_long)
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)
        self.assertEqual(self.get(self.dst, name), b"deep")

    def clean_long(self):
        import shutil
        for root in (self.src, self.dst):
            shutil.rmtree(vc.long_path(root), ignore_errors=True)

    def test_links_are_listed_not_followed(self):
        link = os.path.join(self.src, "link")
        outside = os.path.join(self.tmp.name, "outside")
        self.put(outside, "z.txt", b"z")
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "mklink", "/J", link, outside], check=True, stdout=subprocess.DEVNULL)
        else:
            os.symlink(outside, link)
        self.assertEqual(self.copy(), 0)
        self.assertIn("Skipped on purpose: 1", self.text)
        self.assertFalse(os.path.lexists(os.path.join(self.dst, "link")))

    def test_process_killed_in_the_middle(self):
        for i in range(400):
            self.put(self.src, "many/%03d.bin" % i, os.urandom(100000))
        cmd = [sys.executable, vc.__file__, "copy", self.src, self.dst]
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL)
        many = os.path.join(self.dst, "many")
        end = time.time() + 30
        while time.time() < end and not (os.path.isdir(many) and len(os.listdir(many)) > 20):
            time.sleep(0.005)
        p.kill()
        p.wait()
        self.assertLess(len(os.listdir(many)), 400, "it finished before it could be killed")
        self.assertEqual(self.verify(), 1)
        self.assertEqual(self.copy(), 0)
        self.assertEqual(self.verify(), 0)


if __name__ == "__main__":
    unittest.main()
