"""Convert a Colab practicum notebook into a JupyterLite one.

Usage: python convert.py <in.ipynb> <out.ipynb> <files_prefix>

- First form cell: the three Drive downloads become reads of files that ship with the site
  (content/files/<prefix>_setup.py, grader.py, <prefix>_key.json).
- Colab form cells (#@markdown) get their code hidden, so students see only the button title.
- Outputs and Colab metadata are cleared; solution cells are reset to "# Завдання N".
"""
import json
import re
import sys

LOADER = '''#@markdown **Завантажити дані ноутбука**
import json as _j
def _get(name):
    # JupyterLite: файли практикуму лежать поруч на сайті, вантажимо їх синхронно з того самого домену.
    try:
        with open("files/" + name, encoding="utf-8") as f:
            return f.read()
    except OSError:
        pass
    import js
    from pyodide.http import open_url
    href = str(js.location.href)
    base = href.split("/extensions/")[0].split("/build/")[0]
    return open_url(base + "/files/files/" + name).read()
'''

DRIVE_RE = re.compile(r'_get\("https://drive\.usercontent\.google\.com/download\?id=([^&"]+)[^"]*"\)')


def main(src, dst, prefix):
    nb = json.load(open(src, encoding="utf-8"))
    names = iter([f"{prefix}_setup.py", "grader.py", f"{prefix}_key.json"])
    for c in nb["cells"]:
        c.get("metadata", {}).pop("executionInfo", None)
        c.get("metadata", {}).pop("outputId", None)
        c.get("metadata", {}).pop("colab", None)
        if c["cell_type"] != "code":
            continue
        c["outputs"] = []
        c["execution_count"] = None
        s = "".join(c["source"])
        if "_u.urlopen" in s:
            body = s.split("    return t\n", 1)[1]
            body = DRIVE_RE.sub(lambda m: f'_get("{next(names)}")', body)
            s = LOADER + body
        if c["metadata"].get("cellView") == "form":
            c["metadata"]["jupyter"] = {"source_hidden": True}
        else:
            m = re.match(r"(# Завдання \d+)", s)
            if m:
                s = m.group(1) + "\n"
        c["source"] = s.splitlines(keepends=True)
    nb["metadata"]["kernelspec"] = {"name": "python", "display_name": "Python (Pyodide)", "language": "python"}
    nb["metadata"].pop("colab", None)
    json.dump(nb, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
