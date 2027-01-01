#!/usr/bin/env python3
"""把 Claude 對話和記憶複製到新路徑，並把副本記的工作目錄換成新路徑。

用法：copy-claude-sessions.py <舊絕對路徑> <新絕對路徑>
舊資料夾不會更動。新位置已有而且寫得更多的對話不會覆蓋，可以重複執行。
"""
import json, os, re, shutil, sys
from pathlib import Path

old, new = (p.rstrip("/") for p in sys.argv[1:3])
base = Path.home() / ".claude/projects"
src, dst = (base / re.sub(r"[^A-Za-z0-9]", "-", p) for p in (old, new))


def rewrite(line):
    try:
        data = json.loads(line)
    except ValueError:
        return line
    cwd = data.get("cwd") if isinstance(data, dict) else None
    if not isinstance(cwd, str) or not (cwd == old or cwd.startswith(old + "/")):
        return line
    data["cwd"] = new + cwd[len(old):]
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"


for f in sorted(p for p in src.rglob("*") if p.is_file()):
    out = dst / f.relative_to(src)
    is_session = f.parent == src and f.suffix == ".jsonl"
    if not is_session:
        if not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, out)
        continue
    lines = f.read_bytes().splitlines(keepends=True)
    if out.exists() and len(out.read_bytes().splitlines()) > len(lines):
        print("保留新位置較長的對話：", f.name)
        continue
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_bytes(b"".join(map(rewrite, lines)))
    shutil.copystat(f, tmp)
    os.replace(tmp, out)
    print("已複製：", f.name)
