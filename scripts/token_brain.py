#!/usr/bin/env python3
"""Rank likely relevant repository files under an explicit approximate budget."""
from __future__ import annotations
import argparse
import json
import math
import re
from pathlib import Path

SKIP_DIRS={".git","node_modules","vendor","dist","build","target","__pycache__",".venv","venv","private","datasets","data"}
SKIP_NAMES={".env","credentials","credentials.json","secrets.json","id_rsa","id_ed25519"}
SKIP_SUFFIXES={".pem",".key",".p12",".pfx",".sqlite",".db",".zip",".pdf",".png",".jpg",".jpeg",".gif",".mp4",".mov",".woff",".woff2",".ttf"}
MAX_BYTES=256*1024
WORD=re.compile(r"[a-z0-9_]{2,}",re.I)


def candidates(root: Path):
    for path in root.rglob("*"):
        if path.is_symlink() or not path.is_file():continue
        rel=path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):continue
        if path.name.lower() in SKIP_NAMES or path.suffix.lower() in SKIP_SUFFIXES:continue
        try:
            if path.stat().st_size>MAX_BYTES:continue
            raw=path.read_bytes()
            if b"\x00" in raw:continue
            text=raw.decode("utf-8")
        except (OSError,UnicodeDecodeError):continue
        yield rel.as_posix(),text


def plan(root: Path, query: str, budget: int, max_files: int=60) -> dict:
    if not root.is_dir():raise ValueError("root must be an existing directory")
    if budget<1:raise ValueError("budget must be positive")
    if max_files<1:raise ValueError("max_files must be positive")
    terms={t.lower() for t in WORD.findall(query)}
    rows=[]
    for path,text in candidates(root):
        lower_path=path.lower(); lower_text=text.lower()
        path_hits=sum(1 for t in terms if t in lower_path)
        text_hits=sum(min(3,lower_text.count(t)) for t in terms)
        score=path_hits*5+text_hits
        if score==0:continue
        cost=max(1,math.ceil(len(text)/4))
        rows.append({"path":path,"score":score,"estimated_units":cost,"characters":len(text)})
    rows.sort(key=lambda x:(-x["score"],x["estimated_units"],x["path"]))
    selected=[]; omitted=[]; used=0
    for row in rows:
        if len(selected)>=max_files or used+row["estimated_units"]>budget:
            omitted.append(row["path"]);continue
        selected.append(row);used+=row["estimated_units"]
    return {"query":query,"budget_units":budget,"estimate":"ceil(UTF-8 decoded characters / 4); not model-token telemetry","estimated_used_units":used,"selected":selected,"omitted_relevant_paths":omitted,"candidate_count":len(rows),"content_printed":False,"limitations":["Heuristic rankings can miss dependencies; review the set before use.","Model token counts and savings were not measured.",".gitignore is not interpreted; private exclusions are a fixed conservative list."]}


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("plan");p.add_argument("root",type=Path);p.add_argument("--query",required=True);p.add_argument("--budget",type=int,required=True);p.add_argument("--max-files",type=int,default=60);p.add_argument("--output",type=Path)
    args=parser.parse_args()
    try: result=plan(args.root,args.query,args.budget,args.max_files)
    except ValueError as exc:print(f"ERROR: {exc}");return 2
    rendered=json.dumps(result,indent=2,ensure_ascii=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(rendered,encoding="utf-8")
    print(rendered,end="");return 0


if __name__=="__main__":raise SystemExit(main())
