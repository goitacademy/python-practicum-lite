"""Data for the light task page (variant 3): practice/data/<NN>/tasks.json + setup.py + key.json.

Usage: python make_practice.py <converted.ipynb> <files_dir> <out_root> <NN> [first last]
tasks.json: {"title": ..., "tasks": {"N": {"md": task text without the "## Завдання N" line, "var", "title", "topic"}}}
"""
import json
import re
import shutil
import sys
from pathlib import Path


def main(src, files_dir, out_root, nn, first=None, last=None):
    nb = json.load(open(src, encoding="utf-8"))
    cells = nb["cells"]
    title = re.sub(r"<[^>]+>", "", "".join(cells[0]["source"]).splitlines()[0]).strip()
    key = json.load(open(Path(files_dir) / f"{nn}_key.json", encoding="utf-8"))
    tasks = {}
    for c in cells:
        s = "".join(c["source"])
        m = re.match(r"## Завдання (\d+)\n", s) if c["cell_type"] == "markdown" else None
        if not m:
            continue
        n = int(m.group(1))
        if first and not (int(first) <= n <= int(last)):
            continue
        t = next(t for t in key["tasks"] if t["n"] == n)
        body = s[m.end():].strip() + "\n"
        lead = re.sub(r"[*`]", "", body.split("\n")[0]).strip()
        if "—" in lead and lead.index("—") < 40:   # "**CTR** (...) — визначення" -> "CTR (...)"
            lead = lead.split("—")[0].strip()
        else:
            lead = re.split(r"(?<=[?!])\s|(?<=[^.]\.)\s(?=[А-ЯІЇЄҐA-Z])", lead)[0]
        ttl = lead if len(lead) <= 72 else lead[:68].rsplit(" ", 1)[0].rstrip(",:;") + "…"
        topic = (t.get("where") or "").split("→")[-1].strip()
        tasks[str(n)] = {"md": body, "var": t["var"], "title": ttl, "topic": topic}
    out = Path(out_root) / "data" / nn
    out.mkdir(parents=True, exist_ok=True)
    json.dump({"title": title, "tasks": tasks}, open(out / "tasks.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    shutil.copy(Path(files_dir) / f"{nn}_setup.py", out / "setup.py")
    shutil.copy(Path(files_dir) / f"{nn}_key.json", out / "key.json")
    shutil.copy(Path(files_dir) / "grader.py", Path(out_root) / "data" / "grader.py")
    print(out, "tasks:", ", ".join(tasks))


if __name__ == "__main__":
    main(*sys.argv[1:])
