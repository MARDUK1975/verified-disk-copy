# Verified Disk Copy

**English** · [Español](docs/README.es.md) · [Português](docs/README.pt.md) · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Italiano](docs/README.it.md) · [Русский](docs/README.ru.md) · [简体中文](docs/README.zh.md) · [日本語](docs/README.ja.md)

![Pixel animation: files are copied, each one is checked, and a damaged one is copied again](docs/demo.gif)

You copied a disk full of photos and memories. Did everything arrive intact? This small program copies a folder or a whole disk, then re-reads the copy and checks every file.

## Use it

1. Install [Python](https://www.python.org/downloads/) 3.8 or newer and download `verified_copy.py`.
2. Run this and follow the questions. Choose 1 to copy:

   ```
   python verified_copy.py
   ```

3. When it finishes, eject the destination disk and connect it again. That way the check reads the disk, not the computer's memory.
4. Run it again and choose 2 to verify.

### If you prefer commands

```
python verified_copy.py copy SOURCE DESTINATION
python verified_copy.py verify DESTINATION
```

## What the result means

- `VERIFIED`: every copied file is intact.
- `NOT VERIFIED`: something is missing, damaged or could not be read. The report says which files.
- `STOPPED`: it could not continue. The message says why.

## What it promises

- It only reads the original. It never changes or deletes it.
- It never overwrites or deletes files in the destination. A damaged copy is moved to `_verified-copy/set-aside`.
- You can stop it, or lose power, and run the same command: it continues where it was.
- It keeps no secrets: records and report stay in `_verified-copy`, inside the copy. They contain your file names.
- It does not use the internet.

## Before you trust it

- **Do not erase the original because of one copy.** Keep at least two, in different places.
- If a disk clicks, disconnects or shows read errors, do not use this. Reading can make it worse: ask for professional help.
- It does not keep two folders in sync. If an original changes later, it tells you and leaves the old copy alone.
- It keeps contents, names and modification dates. It does not keep permissions, creation dates or links; skipped links appear in the report.
- Hundreds of thousands of small files can take many hours.
- Tested on Windows 11 and Linux with 18 tests that break copies on purpose. Not tested on macOS.

## Run the tests

```
python -m unittest -v
```

## Credits

Code and documentation written by Claude, an AI model by Anthropic.

## License

[MIT](LICENSE)
