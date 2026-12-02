"""Make one small notebook per task out of a converted practicum notebook.

Usage: python split_tasks.py <converted.ipynb> <out_dir> <prefix> <first> <last>
Each task notebook: short header + how-to, the hidden loader cell, the task text,
the solution cell and the hidden "check" cell. Output: <out_dir>/<prefix>_task_NN.ipynb
"""
import copy
import json
import re
import sys


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def main(src, out_dir, prefix, first, last):
    nb = json.load(open(src, encoding="utf-8"))
    cells = nb["cells"]
    title = re.sub(r"<[^>]+>", "", "".join(cells[0]["source"]).splitlines()[0]).strip()
    loader = next(c for c in cells if c["cell_type"] == "code" and "_get(" in "".join(c["source"]))
    for n in range(int(first), int(last) + 1):
        i = next(k for k, c in enumerate(cells)
                 if c["cell_type"] == "markdown" and "".join(c["source"]).startswith(f"## Завдання {n}\n"))
        block = [cells[i]]
        for c in cells[i + 1:]:
            if c["cell_type"] == "markdown":
                break
            block.append(c)
        head = md(
            f"<font size=\"5\"><b>{title} · Завдання {n}</b></font>\n\n"
            "1. Запусти комірку «Завантажити дані ноутбука» нижче: клік по ній і Shift+Enter.\n"
            "2. Напиши розв'язок під рядком `# Завдання " + str(n) + "` і запусти комірку.\n"
            "3. Запусти «Перевірити завдання " + str(n) + "»."
        )
        out = copy.deepcopy(nb)
        out["cells"] = [head, copy.deepcopy(loader)] + copy.deepcopy(block)
        for c in out["cells"]:
            c.setdefault("metadata", {}).pop("id", None)
            c.pop("id", None)
        path = f"{out_dir}/{prefix}_task_{n:02d}.ipynb"
        json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(path, len(out["cells"]), "cells")


if __name__ == "__main__":
    main(*sys.argv[1:6])
