"""Build code.zip from code/ with local and secret files excluded (SUBMISSION.md "Code ZIP").

    code/.venv/Scripts/python code/package_code.py --dry-run     # list what would be packed
    code/.venv/Scripts/python code/package_code.py               # write ../code.zip (moves an old one aside)

Exclusion is by path/name only; excluded files are never opened.
"""
from __future__ import annotations

import argparse
import fnmatch
import shutil
import sys
import zipfile
from datetime import datetime
from pathlib import Path

CODE = Path(__file__).resolve().parent
REPO = CODE.parent
EXCLUDE_DIRS = {".venv", ".cache", "logs", "__pycache__", ".pytest_cache", "node_modules", ".git", "submission-stage", "dev_traces", "dataset", ".vscode"}
EXCLUDE_FILES = [".env", ".env.*", "*.env", "*.pyc", "*.tmp", "*.zip", ".DS_Store", "Thumbs.db"]
ALLOW_FILES = {"config.example.env"}


def files_to_pack() -> list[Path]:
    out = []
    for p in sorted(CODE.rglob("*")):
        rel = p.relative_to(CODE)
        if any(part in EXCLUDE_DIRS for part in rel.parts) or not p.is_file():
            continue
        if p.name not in ALLOW_FILES and any(fnmatch.fnmatch(p.name, pat) for pat in EXCLUDE_FILES):
            continue
        out.append(rel)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    files = files_to_pack()
    leaked = [f for f in files if f.name == ".env" or (f.suffix == ".env" and f.name not in ALLOW_FILES)]
    if leaked:
        print(f"refusing: secret-like files selected {leaked}", file=sys.stderr)
        return 1
    if a.dry_run:
        for f in files:
            print(f.as_posix())
        print(f"{len(files)} files; .env excluded: {not (CODE / '.env').exists() or Path('.env') not in files}")
        return 0
    target = REPO / "code.zip"
    if target.exists():
        target.rename(target.with_name(f"code.{datetime.now():%Y%m%dT%H%M%S}.zip.bak"))
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(CODE / f, f.as_posix())
    with zipfile.ZipFile(target) as z:
        names = z.namelist()
        assert not any(n.split("/")[-1] == ".env" for n in names), ".env found in archive"
        assert z.testzip() is None
    print(f"wrote {target} ({len(names)} files); verified no .env inside")
    return 0


if __name__ == "__main__":
    sys.exit(main())
