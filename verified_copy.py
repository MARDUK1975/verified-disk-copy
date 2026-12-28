#!/usr/bin/env python3
"""Copy a folder or a whole disk, then prove that every file arrived intact.

    python verified_copy.py                      asks what to do
    python verified_copy.py copy SOURCE DEST     copies; run it again to resume
    python verified_copy.py verify DEST          re-reads the copy and checks every file

The source is only read. Nothing is deleted or overwritten in the destination.
Needs Python 3.8 or newer and nothing else.
"""
import errno
import hashlib
import json
import os
import shutil
import stat
import sys
import time

OURS = "_verified-copy"  # our records, inside the destination
CHUNK = 1 << 20
SPARE = 200 << 20  # always leave this much free space
# Only skipped at the top of the source. They are listed in the report.
SYSTEM = {"system volume information", "$recycle.bin", "recycler", "lost+found", ".trashes",
          ".spotlight-v100", ".fseventsd", ".temporaryitems", ".documentrevisions-v100", OURS}
LINK_TAGS = {0xA0000003, 0xA000000C}  # Windows junction and symbolic link


class Stop(Exception):
    """Something that makes it pointless or unsafe to go on."""


class ReadError(Exception):
    """The source file could not be read."""


def long_path(path):
    """Absolute path that also works beyond 260 characters on Windows."""
    path = os.path.abspath(path)
    if os.name != "nt" or path.startswith("\\\\?\\"):
        return path
    return "\\\\?\\UNC\\" + path[2:] if path.startswith("\\\\") else "\\\\?\\" + path


def join(root, rel):
    return os.path.join(root, *rel.split("/"))


def size_text(n):
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1000:
            return "%d %s" % (n, unit) if unit == "bytes" else "%.1f %s" % (n, unit)
        n /= 1000
    return "%.2f TB" % n


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(CHUNK)
            if not block:
                return h.hexdigest()
            h.update(block)


def stay_awake():
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)


class Progress:
    def __init__(self, total):
        self.total, self.done, self.start, self.last = total, 0, time.time(), time.time()

    def add(self, n):
        self.done += n
        now = time.time()
        if now - self.last >= 10:
            self.last = now
            speed = self.done / max(now - self.start, 0.001)
            left = max(self.total - self.done, 0) / max(speed, 1) / 60
            print("  %s of %s, %s/s, about %d min left" % (
                size_text(self.done), size_text(self.total), size_text(speed), left + 1), flush=True)


class Records:
    """One JSON line per event in files.jsonl. The last line about a file wins."""

    def __init__(self, dest):
        self.folder = os.path.join(dest, OURS)
        self.path = os.path.join(self.folder, "files.jsonl")
        self.state_path = os.path.join(self.folder, "state.json")
        self.files = {}
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                for line in f:
                    try:
                        item = json.loads(line)
                        self.files[item["path"]] = item
                    except (ValueError, KeyError, TypeError):
                        pass  # a line cut by a power failure: that file is checked again
        self.out = None

    def add(self, **item):
        if self.out is None:
            os.makedirs(self.folder, exist_ok=True)
            self.out = open(self.path, "a", encoding="utf-8", newline="\n")
            self.out.write("\n")  # never continue a line that was cut
        self.out.write(json.dumps(item) + "\n")
        self.out.flush()
        self.files[item["path"]] = item

    def close(self):
        if self.out:
            self.out.flush()
            os.fsync(self.out.fileno())
            self.out.close()
            self.out = None

    def save_state(self, **state):
        os.makedirs(self.folder, exist_ok=True)
        with open(self.state_path + ".new", "w", encoding="utf-8") as f:
            json.dump(state, f, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(self.state_path + ".new", self.state_path)

    def state(self):
        try:
            with open(self.state_path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return {}


def scan(source):
    """Returns folders, files, skipped and problems found in the source."""
    folders, files, skipped, problems = [], [], [], []
    pending = [""]
    while pending:
        base = pending.pop()
        try:
            with os.scandir(join(source, base) if base else source) as it:
                entries = sorted(it, key=lambda e: e.name)
        except OSError as e:
            if not base:
                raise Stop("The source cannot be read: %s" % e)
            problems.append(["CANNOT READ FOLDER", base, str(e)])
            continue
        for e in entries:
            rel = base + "/" + e.name if base else e.name
            try:
                s = e.stat(follow_symlinks=False)
            except OSError as x:
                problems.append(["CANNOT READ", rel, str(x)])
                continue
            if not base and e.name.lower() in SYSTEM:
                skipped.append(["SYSTEM FOLDER", rel])
            elif stat.S_ISLNK(s.st_mode) or getattr(s, "st_reparse_tag", 0) in LINK_TAGS:
                skipped.append(["LINK", rel])
            elif stat.S_ISDIR(s.st_mode):
                folders.append(rel)
                pending.append(rel)
            elif stat.S_ISREG(s.st_mode):
                files.append((rel, s.st_size, s.st_mtime_ns))
            else:
                skipped.append(["SPECIAL FILE", rel])
    return folders, files, skipped, problems


def copy_one(src, dst, temp, progress):
    """Copies through a temporary file. The final name appears only when it is complete."""
    h, size = hashlib.sha256(), 0
    try:
        f = open(src, "rb")
    except OSError as e:
        raise ReadError(str(e))
    with f:
        before = os.fstat(f.fileno())
        with open(temp, "wb") as out:
            while True:
                try:
                    block = f.read(CHUNK)
                except OSError as e:
                    raise ReadError(str(e))
                if not block:
                    break
                h.update(block)
                out.write(block)
                size += len(block)
                progress.add(len(block))
            out.flush()
            os.fsync(out.fileno())
        after = os.fstat(f.fileno())
    if size != before.st_size or (after.st_size, after.st_mtime_ns) != (before.st_size, before.st_mtime_ns):
        raise ReadError("the file changed while it was being copied")
    try:
        os.utime(temp, ns=(before.st_mtime_ns, before.st_mtime_ns))
    except (OSError, OverflowError):
        pass  # the date is a convenience; the content is what counts
    if os.path.lexists(dst):
        raise FileExistsError(errno.EEXIST, "a file with this name appeared in the destination")
    os.rename(temp, dst)
    return h.hexdigest(), before.st_size, before.st_mtime_ns


def set_aside(records, dst, rel):
    """Moves a damaged copy out of the way. It is never deleted."""
    folder = os.path.join(records.folder, "set-aside", time.strftime("%Y%m%d-%H%M%S"))
    target = join(folder, rel)
    n = 1
    while os.path.lexists(target):
        target = join(folder + "-%d" % n, rel)
        n += 1
    os.makedirs(os.path.dirname(target), exist_ok=True)
    os.rename(dst, target)


def check_places(source, dest):
    if not os.path.isdir(source):
        raise Stop("The source folder does not exist: %s" % source)
    a, b = os.path.normcase(os.path.realpath(source)), os.path.normcase(os.path.realpath(dest))
    try:
        common = os.path.commonpath([a, b])
    except ValueError:
        common = None  # different drives
    if common in (a, b):
        raise Stop("Source and destination cannot be inside one another.")


def report(records, title, problems, skipped, extra=()):
    path = os.path.join(records.folder, "report.txt")
    with open(path, "w", encoding="utf-8", errors="backslashreplace") as f:
        f.write("%s\n%s\n" % (title, time.strftime("%Y-%m-%d %H:%M:%S")))
        for line in extra:
            f.write(line + "\n")
        f.write("\nProblems: %d\n" % len(problems))
        for p in problems:
            f.write("  " + " | ".join(p) + "\n")
        f.write("\nSkipped on purpose: %d\n" % len(skipped))
        for p in skipped:
            f.write("  " + " | ".join(p) + "\n")
    for p in problems[:20]:
        print("  " + " | ".join(p))
    if len(problems) > 20:
        print("  ... and %d more in the report" % (len(problems) - 20))
    print("Report: " + path.replace("\\\\?\\", ""))


def copy(source, dest):
    check_places(source, dest)
    source, dest = long_path(source), long_path(dest)
    print("Looking at the source...", flush=True)
    folders, files, skipped, problems = scan(source)
    if not files:
        raise Stop("No files found in the source. Is the disk connected?")
    source_device = os.stat(source).st_dev
    os.makedirs(dest, exist_ok=True)
    if os.stat(dest).st_dev == source_device:
        print("WARNING: source and destination are on the same disk. If that disk fails, you lose both.")
    records = Records(dest)

    def finished(rel, size, mtime):
        old = records.files.get(rel)
        if not old or old.get("bad") or old["size"] != size or old["mtime_ns"] != mtime:
            return False
        try:
            return os.path.getsize(join(dest, rel)) == size
        except OSError:
            return False

    todo = [f for f in files if not finished(*f)]
    need = sum(size for rel, size, _ in todo
               if not os.path.lexists(join(dest, rel)) or records.files.get(rel, {}).get("bad"))
    if shutil.disk_usage(dest).free < need + SPARE:
        raise Stop("Not enough space: %s needed, %s free." % (
            size_text(need + SPARE), size_text(shutil.disk_usage(dest).free)))
    print("%d files, %s. Already copied: %d. To do: %d." % (
        len(files), size_text(sum(f[1] for f in files)), len(files) - len(todo), len(todo)), flush=True)
    records.save_state(complete=False, problems=[], skipped=skipped)
    stay_awake()
    temp = os.path.join(records.folder, "copying.tmp")
    progress = Progress(sum(f[1] for f in todo))
    try:
        for rel in folders:
            try:
                os.makedirs(join(dest, rel), exist_ok=True)
            except OSError as e:
                problems.append(["CANNOT CREATE FOLDER", rel, str(e)])
        for rel, size, _ in todo:
            src, dst = join(source, rel), join(dest, rel)
            try:
                if os.path.lexists(dst) and records.files.get(rel, {}).get("bad"):
                    set_aside(records, dst, rel)
                if os.path.lexists(dst):
                    # Not recorded, or changed since: accept it only if the content is identical.
                    same = False
                    if os.path.isfile(dst) and not os.path.islink(dst) and os.path.getsize(dst) == size:
                        try:
                            s = os.stat(src)
                            digest = file_hash(src)
                        except OSError as e:
                            raise ReadError(str(e))
                        same = digest == file_hash(dst)
                    progress.add(size)
                    if not same:
                        problems.append(["DIFFERENT FILE ALREADY THERE, not touched", rel])
                        continue
                    records.add(path=rel, size=s.st_size, mtime_ns=s.st_mtime_ns, sha256=digest)
                else:
                    digest, real, mtime = copy_one(src, dst, temp, progress)
                    records.add(path=rel, size=real, mtime_ns=mtime, sha256=digest)
            except ReadError as e:
                try:
                    alive = os.stat(source).st_dev == source_device and bool(os.listdir(source))
                except OSError:
                    alive = False
                if not alive:
                    raise Stop("The source disk was disconnected. Connect it and run the same command.")
                problems.append(["CANNOT READ", rel, str(e)])
            except OSError as e:
                if e.errno == errno.ENOSPC:
                    raise Stop("The destination is full. Nothing already copied was lost.")
                if not os.path.isdir(records.folder):
                    raise Stop("The destination disk was disconnected. Connect it and run the same command.")
                problems.append(["CANNOT WRITE", rel, str(e)])
    finally:
        try:
            records.close()
        except OSError:
            pass
    records.save_state(complete=True, problems=problems, skipped=skipped, files=[f[0] for f in files])
    title = "COPIED, NOT VERIFIED YET" if not problems else "COPIED WITH PROBLEMS"
    print("\n%s. Problems: %d. Skipped on purpose: %d." % (title, len(problems), len(skipped)))
    report(records, title, problems, skipped)
    print("Next: eject the destination disk, connect it again and run: verify")
    return 1 if problems else 0


def verify(dest):
    dest = long_path(dest)
    records = Records(dest)
    state = records.state()
    if not records.files and not state:
        raise Stop("There is no copy made by this tool in that folder.")
    problems = [list(p) for p in state.get("problems", [])]
    skipped = state.get("skipped", [])
    if not state.get("complete"):
        problems.append(["COPY NOT FINISHED", "run copy again"])
    known = {p[1] for p in problems}
    for rel in state.get("files", []):
        if rel not in records.files and rel not in known:
            problems.append(["NEVER COPIED", rel])
    items = sorted(records.files.values(), key=lambda i: i["path"])
    print("Reading %d files, %s..." % (len(items), size_text(sum(i["size"] for i in items))), flush=True)
    stay_awake()
    progress, good = Progress(sum(i["size"] for i in items)), 0
    try:
        for item in items:
            rel, what = item["path"], None
            try:
                if file_hash(join(dest, rel)) != item["sha256"]:
                    what = ["DAMAGED", rel]
            except FileNotFoundError:
                if not os.path.isdir(records.folder):
                    raise Stop("The disk was disconnected.")
                what = ["MISSING", rel]
            except OSError as e:
                if not os.path.isdir(records.folder):
                    raise Stop("The disk was disconnected.")
                what = ["CANNOT READ THE COPY", rel, str(e)]
            progress.add(item["size"])
            if what:
                problems.append(what)
                if not item.get("bad"):
                    records.add(**dict(item, bad=True))
            else:
                good += 1
                if item.get("bad"):
                    records.add(**{k: v for k, v in item.items() if k != "bad"})
    finally:
        records.close()
    title = "VERIFIED: every copied file is intact" if not problems else "NOT VERIFIED: there are problems"
    print("\n%s. Good files: %d. Problems: %d. Skipped on purpose: %d." % (title, good, len(problems), len(skipped)))
    report(records, title, problems, skipped, ["Good files: %d" % good])
    if problems:
        print("Keep the original. Connect it and run copy again: only what is missing or damaged is copied.")
    return 1 if problems else 0


def ask():
    clean = lambda text: input(text).strip().strip("\"'")
    print("1 = copy (or resume a copy)\n2 = verify a copy")
    choice = clean("Choose 1 or 2: ")
    if choice == "1":
        source, dest = clean("Folder or disk to copy: "), clean("Where to put the copy: ")
        if not source or not dest:
            raise Stop("Both folders are needed.")
        print("\nFrom: %s\nTo:   %s" % (os.path.abspath(source), os.path.abspath(dest)))
        if clean("Type yes to start: ").lower() not in ("yes", "y"):
            raise Stop("Nothing was done.")
        return copy(source, dest)
    if choice == "2":
        dest = clean("Folder with the copy: ")
        if dest:
            return verify(dest)
    raise Stop("Nothing was done.")


def main(args):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        if not args:
            return ask()
        if args[0] == "copy" and len(args) == 3:
            return copy(args[1], args[2])
        if args[0] == "verify" and len(args) == 2:
            return verify(args[1])
        print(__doc__)
        return 2
    except Stop as e:
        print("STOPPED: %s" % e)
    except (KeyboardInterrupt, EOFError):
        print("\nSTOPPED by you. Run the same command to continue.")
    except OSError as e:
        print("STOPPED: %s" % e)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
