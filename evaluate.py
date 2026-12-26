"""Measures the checker on cases.txt.  Run: python evaluate.py [practice|exam] [--save]"""
import json
import sys
from collections import Counter
from pathlib import Path

from checker import NAMES, check

HERE = Path(__file__).resolve().parent


def load(which):
    for line in (HERE / "cases.txt").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            group, faults, text = line.split(" | ", 2)
            if group == which:
                yield text, set() if faults == "-" else set(faults.split(","))


def measure(which):
    n = Counter(); kinds = {k: Counter() for k in NAMES}; wrong = []
    for text, faults in load(which):
        found = check(text)
        errors = {f["type"] for f in found if f["level"] == "error"}
        asked = {f["type"] for f in found if f["level"] == "check"} - errors
        n["texts"] += 1; n["clean_texts"] += not faults
        n["clean_with_false_error"] += not faults and bool(errors)
        n["clean_with_question"] += not faults and not errors and bool(asked)
        n["false_errors"] += len(errors - faults)
        for k in faults:
            how = "found" if k in errors else "asked" if k in asked else "missed"
            n["faults"] += 1; n[how] += 1; kinds[k][how] += 1; kinds[k]["faults"] += 1
        if errors - faults or faults - errors or asked - faults:
            wrong.append(f"  real: {', '.join(sorted(faults)) or 'none'} | errors: {', '.join(sorted(errors)) or 'none'} | asked: {', '.join(sorted(asked)) or 'none'}\n    {text}")
    return n, kinds, wrong


if __name__ == "__main__":
    which = next((a for a in sys.argv[1:] if a in ("practice", "exam")), "exam")
    n, kinds, wrong = measure(which)
    print(f"{which}: {n['texts']} texts, {n['faults']} faults, {n['clean_texts']} clean texts")
    print(f"found as errors {n['found']}, passed to a person {n['asked']}, missed {n['missed']}")
    print(f"false errors {n['false_errors']}; clean texts with a false error {n['clean_with_false_error']}, with a question {n['clean_with_question']}")
    for k, c in kinds.items():
        print(f"  {k:17} {c['found']} found, {c['asked']} asked, {c['missed']} missed of {c['faults']}")
    print("\nNot perfect on:", *wrong, sep="\n")
    if "--save" in sys.argv:
        names = ("texts", "clean_texts", "faults", "found", "asked", "missed", "false_errors", "clean_with_false_error", "clean_with_question")
        (HERE / "results.json").write_text(json.dumps({"set": which, **{k: n[k] for k in names}, "by_type": {k: dict(c) for k, c in kinds.items()}}, indent=1), encoding="utf-8")
