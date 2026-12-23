"""Read-only check for common Obsidian wiki links, excluding code and retired notes."""
import argparse
from collections import defaultdict
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote

def lines(path):
    fence = None
    comment = False
    for i, s in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if fence:
            if re.fullmatch(r"\s*" + fence[0] + "{%d,}" % len(fence) + r"\s*", s):
                fence = None
            continue
        m = re.match(r"^\s*(`{3,}|~{3,})", s)
        if m:
            fence = m[1]
            continue
        s = re.sub(r"(`+)(.+?)\1", lambda m: m[2].replace("[[", "［［") if s.startswith("#") else "", s)
        parts = s.split("%%")
        s = "".join(parts[int(comment)::2])
        comment ^= len(parts) % 2 == 0
        yield i, s

def norm(s):
    return " ".join(s.replace("`","").split()).casefold()

def check(root):
    notes, headings, lookup = {}, {}, defaultdict(set)
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if any(x.startswith(".") for x in rel.parts) or rel.parts[:2] == ("编程","WordGraph") or not p.is_file():
            continue
        name = rel.as_posix()
        keys = {name, p.name}
        if p.suffix.lower() == ".md":
            keys.update((name[:-3], p.stem))
            notes[name] = list(lines(p))
            headings[name] = {norm(m[1]) for _,s in notes[name] if (m:=re.match(r"^#{1,6}\s+(.+?)\s*$",s))}
        for k in keys:
            lookup[k.casefold()].add(name)
    if not notes:
        raise SystemExit("未找到 Markdown 笔记，请检查目录")
    count = errors = 0
    for name, rows in notes.items():
        for i, s in rows:
            for target in re.findall(r"(?<!\\)\[\[([^\]\n]+)\]\]", s):
                dest, _, h = unquote(target.replace("\\|","|").split("|")[0]).partition("#")
                dest = dest.strip().casefold()
                local = posixpath.normpath(posixpath.join(posixpath.dirname(name), dest)).casefold()
                hits = {name} if not dest else lookup.get(local) or lookup.get(dest.lstrip("/"),set())
                count += 1
                if len(hits) != 1:
                    msg = "重名待核对" if hits else "缺文件"
                elif h and not h.startswith("^") and norm(h.split("#")[-1]) not in headings.get(next(iter(hits)),set()):
                    msg = "缺标题"
                else:
                    continue
                print(f"{name}:{i} {msg} [[{target}]]")
                errors += 1
    print(f"{len(notes)} 篇，{count} 条 Wiki 链接，{errors} 处待核对")
    return int(bool(errors))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    raise SystemExit(check(parser.parse_args().root.resolve(strict=True)))

