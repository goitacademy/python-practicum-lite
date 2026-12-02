"""Grader that runs inside the student's Colab session (brief, section 9).

Based on the HW1 sample: `need`, `check`, frame comparison, the "Завдання N: що не так" message.
Added: hashed expected values, hints for typical wrong answers, explanations after a correct
answer, "where in the course" pointers, function-usage checks via `ast`, collection of all errors.

The key file (JSON, one per notebook) is produced by the build from the reference solution.
"""
from __future__ import annotations

import ast
import json

"""Canonical representation of a task result and its hash.

The same function runs at build time (on the reference solution) and in Colab (on the student's
variables), so expected values never live in the student notebook in clear form (brief 9.3, switch).
"""

import hashlib
import json
import math

FLOAT_DIGITS = 6


def _scalar(v):
    try:
        import numpy as np
        if isinstance(v, np.generic):
            v = v.item()
    except ImportError:
        pass
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, float):
        if math.isnan(v):
            return "NaN"
        return round(v, FLOAT_DIGITS)
    if isinstance(v, (int, str)):
        return v
    return repr(v)


def canonical(v):
    """JSON-serialisable canonical form. Type is part of the form: 3 != 3.0 != '3'.

    NumPy scalars count as the matching Python type: numpy.float64(2.5) == 2.5, numpy.int64(3) == 3.
    """
    try:
        import numpy as np
        if isinstance(v, np.generic):
            v = v.item()
    except ImportError:
        pass
    try:
        import pandas as pd
    except ImportError:
        pd = None
    if pd is not None and isinstance(v, pd.DataFrame):
        return {"__df__": {"columns": [str(c) for c in v.columns], "dtypes": [str(t) for t in v.dtypes],
                           "index": [canonical(i) for i in v.index.tolist()],
                           "rows": [[canonical(x) for x in r] for r in v.itertuples(index=False, name=None)]}}
    if pd is not None and isinstance(v, pd.Series):
        return {"__series__": {"name": str(v.name), "dtype": str(v.dtype),
                               "index": [canonical(i) for i in v.index.tolist()],
                               "values": [canonical(x) for x in v.tolist()]}}
    if pd is not None and isinstance(v, pd.Timestamp):
        return {"__ts__": v.isoformat()}
    if isinstance(v, dict):
        return {"__dict__": sorted([[json.dumps(canonical(k), sort_keys=True), canonical(x)] for k, x in v.items()])}
    if isinstance(v, (set, frozenset)):
        return {"__set__": sorted(json.dumps(canonical(x), sort_keys=True) for x in v)}
    if isinstance(v, tuple):
        return {"__tuple__": [canonical(x) for x in v]}
    if isinstance(v, list):
        return [canonical(x) for x in v]
    return {"__t__": type(v).__name__, "v": _scalar(v)}


def digest(v) -> str:
    return hashlib.sha256(json.dumps(canonical(v), sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


SETTINGS = {
    "show_all_errors": True,      # brief 9.3 assumption 1 (switch)
    "hashed_expected": True,      # brief 9.3 assumption 2 (switch)
    "check_axes": True,           # brief 9.3 assumption 3 (switch), notebooks 35-38
}


class TaskFailed(Exception):
    pass


def need(ns, name, task):
    if name not in ns:
        raise TaskFailed(f"{task}: не створено змінну `{name}`.")
    return ns[name]


def check(condition, task, msg):
    if not condition:
        raise TaskFailed(f"{task}: {msg}")


def normalize(value, spec):
    """Bring a result to the agreed form before hashing (same on build and in Colab)."""
    try:
        import pandas as pd
    except ImportError:
        return value
    if isinstance(value, (pd.DataFrame, pd.Series)):
        st = spec.get("sort_ties")
        if st:   # order of tied rows depends on the sort algorithm: make it the same for everyone
            asc = st.get("ascending", True)
            if isinstance(value, pd.DataFrame):
                value = value.sort_index(kind="mergesort").sort_values(st["by"], ascending=asc, kind="mergesort")
            else:
                value = value.sort_index(kind="mergesort").sort_values(ascending=asc, kind="mergesort")
        if spec.get("ignore_name"):   # same numbers, different Series/column-index name are one answer
            value = value.rename(None) if isinstance(value, pd.Series) else value.rename_axis(columns=None)
        if spec.get("sort_by"):
            value = value.sort_values(spec["sort_by"], kind="mergesort")
        if spec.get("reset_index"):
            value = value.reset_index(drop=True)
    return value


def _cell_source(ns, n):
    """Latest executed cell that starts with `# Завдання N`."""
    hist = ns.get("In") or ns.get("_ih") or []
    marker = f"# Завдання {n}"
    for src in reversed(hist):
        first = src.lstrip().splitlines()[0] if src.strip() else ""
        if first.strip() == marker or first.strip().startswith(marker + " "):
            return src
    return None


def _calls(src):
    names = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Call):
            f = node.func
            fname = f.id if isinstance(f, ast.Name) else ("." + f.attr if isinstance(f, ast.Attribute) else None)
            if fname:
                names.add(fname)
                for kw in node.keywords:          # keyword arguments: <kw:sep>, .read_csv:sep
                    if kw.arg:
                        names.update((f"<kw:{kw.arg}>", f"{fname}:{kw.arg}"))
        elif isinstance(node, ast.Attribute):        # attribute read without a call, e.g. @pi for math.pi
            names.add(f"@{node.attr}")
        elif isinstance(node, ast.BinOp):            # e.g. <FloorDiv>, <Mod>, <Div>
            names.add(f"<{type(node.op).__name__}>")
        elif isinstance(node, ast.Compare):          # e.g. <Is>, <IsNot>, <Eq>
            names.update(f"<{type(op).__name__}>" for op in node.ops)
        elif isinstance(node, ast.AugAssign):        # e.g. <AugAdd> for +=, <AugMult> for *=
            names.add(f"<Aug{type(node.op).__name__}>")
        elif isinstance(node, ast.UnaryOp):          # e.g. <Invert> for ~, <Not>
            names.add(f"<{type(node.op).__name__}>")
        elif isinstance(node, ast.JoinedStr):
            names.add("<fstring>")
        elif isinstance(node, (ast.For, ast.While)):
            names.add("<loop>")
            names.add("<for>" if isinstance(node, ast.For) else "<while>")
        elif isinstance(node, ast.If):               # <if>, <elif>, <else>, <nested_if>
            names.add("<if>")
            # `elif` and `else:` + indented `if` give the same AST; the column tells them apart
            is_elif = (len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If)
                       and node.orelse[0].col_offset == node.col_offset)
            if is_elif:
                names.add("<elif>")
            elif node.orelse:
                names.add("<else>")
            branches = node.body + ([] if is_elif else node.orelse)
            if any(isinstance(n, ast.If) for b in branches for n in ast.walk(b)):
                names.add("<nested_if>")
        elif isinstance(node, ast.Import):           # <import:math>, <as>
            for a in node.names:
                names.add(f"<import:{a.name}>")
                if a.asname:
                    names.update(("<as>", f"<as:{a.name}={a.asname}>"))
        elif isinstance(node, ast.ImportFrom):       # <from:math>, <from:math.sqrt>, <as>
            names.add(f"<from:{node.module}>")
            for a in node.names:
                names.add(f"<from:{node.module}.{a.name}>")
                if a.asname:
                    names.update(("<as>", f"<as:{node.module}.{a.name}={a.asname}>"))
        elif isinstance(node, ast.IfExp):
            names.add("<ternary>")
        elif isinstance(node, ast.Break):
            names.add("<break>")
        elif isinstance(node, ast.Continue):
            names.add("<continue>")
        elif isinstance(node, ast.comprehension):
            names.add("<comprehension>")
    return names


def _is_sorted(value, st):
    """Result is ordered by the key (pandas puts missing values last in both directions)."""
    try:
        import pandas as pd
        key = value[st["by"]] if isinstance(value, pd.DataFrame) else value
        k = list(key)
        n_known = int(key.notna().sum())
        if key.iloc[n_known:].notna().any():
            return False
        known = k[:n_known]
        pairs = zip(known, known[1:])
        return all(a <= b for a, b in pairs) if st.get("ascending", True) else all(a >= b for a, b in pairs)
    except Exception:
        return False


def _type_name(value):
    """Type name for messages; NumPy scalars report as the Python type (float64 -> float)."""
    try:
        import numpy as np
        if isinstance(value, np.generic):
            return type(value.item()).__name__
    except ImportError:
        pass
    return type(value).__name__


def grade_task(ns, t):
    n, label = t["n"], f"Завдання {t['n']}"
    where = t.get("where")
    value = need(ns, t["var"], label)
    st = t.get("sort_ties")
    if st and not _is_sorted(value, st):
        raw = "unsorted:" + digest(value)
        for w in t.get("wrong", []):
            if raw == w["hash"]:
                raise TaskFailed(f"{label}: `{t['var']}` не збігається з очікуваним.\n{w['hint']}")
        raise TaskFailed(f"{label}: рядки `{t['var']}` не впорядковано так, як просить умова."
                         + (f"\nДе це в курсі: {where}." if where else ""))
    got = digest(normalize(value, t))
    if got != t["expected"]:
        for w in t.get("wrong", []):
            if got == w["hash"]:
                raise TaskFailed(f"{label}: `{t['var']}` не збігається з очікуваним.\n{w['hint']}")
        if t.get("type") and _type_name(value) != t["type"]:
            raise TaskFailed(f"{label}: `{t['var']}` має бути типу {t['type']}, а зараз {_type_name(value)}."
                             + (f"\nДе це в курсі: {where}." if where else ""))
        raise TaskFailed(f"{label}: `{t['var']}` не збігається з очікуваним." +
                         (f"\nДе це в курсі: {where}." if where else ""))
    fr = t.get("functions")
    if fr:
        src = _cell_source(ns, n)
        check(src is not None, label, f"не знайшла комірку, що починається з `# Завдання {n}`. Не видаляй цей рядок.")
        used = _calls(src)
        for req in fr.get("required", []):
            check(req in used, label, fr.get("required_msg", f"розв'яжи задачу через `{req.strip('.<>')}`."))
        for forb in fr.get("forbidden", []):
            check(forb not in used, label, fr.get("forbidden_msg", f"тут не можна використовувати `{forb.strip('.<>')}`."))
    return t.get("explanation")


def run(ns, key):
    """Check every task of the notebook. `key` is the parsed key file."""
    errors, passed, lines = [], 0, []
    for name, h in key.get("inputs", {}).items():
        if name in ns and digest(ns[name]) != h:
            lines.append(f"Вихідні дані `{name}` змінено. Перезапусти першу комірку і розв'язуй, не змінюючи їх.")
    for t in key["tasks"]:
        try:
            expl = grade_task(ns, t)
            passed += 1
            lines.append(f"Завдання {t['n']}: правильно." + (f"\n{expl}" if expl else ""))
        except TaskFailed as e:
            errors.append(str(e))
            lines.append(str(e))
            if not SETTINGS["show_all_errors"]:
                break
        except Exception as e:  # student code produced something unexpected
            msg = f"Завдання {t['n']}: перевірка не змогла прочитати результат ({type(e).__name__})."
            errors.append(msg)
            lines.append(msg)
            if not SETTINGS["show_all_errors"]:
                break
    total = len(key["tasks"])
    print("\n\n".join(lines))
    print(f"\nПройдено {passed} з {total}.")
    return passed, total, errors


def run_from_file(ns, path):
    with open(path, encoding="utf-8") as f:
        return run(ns, json.load(f))