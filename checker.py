"""Finds typesetting mistakes in science text with LaTeX maths between $ signs.

Run:  python checker.py "A block of mass $5kg$ is pulled with $\\text{F} = 10\\,N$."
      python checker.py --file question.txt
Needs only Python. It never changes the text.

Every finding is an "error" (clear from the text itself) or a "check"
(depends on the meaning, so a person should decide).
"""
import re
import sys

ELEMENTS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr
Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pt Au Hg Tl Pb Bi Rn Ra Th U W""".split())
LONG_UNITS = """kg mg cm mm km nm pm mol kJ MJ kW MW kPa MPa Pa Hz kHz MHz GHz eV keV MeV mA kV mV mL kN mN ms Wb atm rad""".split()
SHORT_UNITS = list("mgsNJWVACKTLF")
UNITS = set(LONG_UNITS + SHORT_UNITS)
# Pairs of letters that are elements but are far more often quantities, or that can be either.
DOUBTFUL = {"PV", "VI", "IV", "KI", "CO", "NO", "CV", "HF", "BI", "IB", "NI", "KV", "HI", "VC", "UV", "CN", "OH", "HP", "PS"}
SINGLE_GASES = {"H", "N", "O", "F", "Cl", "Br", "I"}
NAMES = {
    "unit_italic": "Unit is in italic maths letters. Set it upright, e.g. \\text{kg}.",
    "unit_space": "No space between the number and its unit.",
    "formula_italic": "Chemical formula is in italic maths letters. Set it upright, e.g. \\text{H}_2\\text{O}.",
    "formula_digits": "Numbers in the formula are not subscripts.",
    "function_italic": "Function name is in italic letters. Use \\sin, \\log and so on.",
    "variable_upright": "Quantity is upright. Quantities are italic.",
    "charge_order": "Charge is written sign first. Write the number first, e.g. 2+.",
    "degree_zero": "A zero or letter o is used as the degree sign. Use ^\\circ.",
}

LONG = "|".join(sorted(LONG_UNITS, key=len, reverse=True))
GAP = r"(?:\\[,;:! ]|~|\\quad|\s)"
UPRIGHT = re.compile(r"\\(?:text|mathrm)\s*\{([^{}]*)\}")
ATOM = r"[A-Z][a-z]?(?:_\{?\d+\}?)?"
FORMULA = re.compile(rf"(?<![A-Za-z\\])(?:{ATOM}|\((?:{ATOM})+\)_\{{?\d+\}}?)+(?:\^\{{?\d*[+-]\d*\}}?)?(?![A-Za-z_])")
PROSE_FORMULA = re.compile(r"(?<![A-Za-z0-9])(?:[A-Z][a-z]?\d*|\((?:[A-Z][a-z]?\d*)+\)\d*){1,}(?![A-Za-z0-9])")


def _finding(kind, where, level="error"):
    return {"type": kind, "where": where, "level": level, "message": NAMES[kind]}


def _atoms(run):
    """Splits H_2SO_4 into [("H", 2), ("S", None), ("O", 4)], or returns None if a part is no element."""
    parts = [(a, int(n) if n else None) for a, n in re.findall(r"([A-Z][a-z]?)_?\{?(\d+)?\}?", re.sub(r"\^.*$", "", run))]
    return parts if parts and all(a in ELEMENTS for a, _ in parts) else None


def _formula_level(run):
    """Says whether italic letters are surely a formula, may be one, or are not one."""
    atoms = _atoms(run)
    if not atoms:
        return None
    names, counts = [a for a, _ in atoms], [n for _, n in atoms]
    charged = "^" in run
    if 1 in counts:                                   # nobody writes a subscript 1 in a formula
        return None
    if len(atoms) == 1:
        if charged:
            return "error"
        return "check" if names[0] in SINGLE_GASES and counts[0] == 2 else None
    if "".join(names) in DOUBTFUL and not charged:
        return "check" if any(counts) else None
    if len(set(counts)) == 1 and counts[0] and "".join(names) != "HO":
        return "check"                                # P_2V_2 looks like this too
    if any(counts) or charged or any(len(a) == 2 for a in names):
        return "error"
    return None


def _check_maths(maths, sentence):
    found = []
    # Hide upright parts, keeping positions, so only italic letters are left.
    bare = UPRIGHT.sub(lambda m: "\0" * len(m.group()), maths)

    for m in re.finditer(rf"\d\s*({GAP}+)?\s*({LONG}|[{''.join(SHORT_UNITS)}])(?![A-Za-z])", bare):
        gap, unit = m.group(1), m.group(2)
        if re.search(r"[_^]\{?\d*$", bare[: m.start() + 1]):
            continue                                  # the digit is a subscript or a power
        if unit in LONG_UNITS or (gap and "\\" in gap or gap and "~" in gap):
            found.append(_finding("unit_italic", m.group()))
            if not gap:
                found.append(_finding("unit_space", m.group()))
        else:
            found.append(_finding("unit_italic", m.group(), "check"))   # 2m: two metres, or twice the mass?

    for m in re.finditer(r"\d(\s*)\\(?:text|mathrm)\s*\{\s*([^{}]*)\}", maths):
        unit = re.match(r"[A-Za-z]+", m.group(2))
        if unit and unit.group() in UNITS and not m.group(2).startswith(" ") and not re.search(r"\{\s", m.group()):
            if not re.search(r"[_^]\{?\d*$", maths[: m.start() + 1]):
                found.append(_finding("unit_space", m.group()))

    for m in FORMULA.finditer(bare):
        if re.sub(r"_\{?\d+\}?", "_1", m.group()) in bare and "_1" not in m.group() and "_" in m.group():
            continue                                  # C_2V_2 beside C_1V_1: two states, not a formula
        level = _formula_level(m.group())
        if level:
            found.append(_finding("formula_italic", m.group(), level))

    for m in re.finditer(r"(?<!\\)(?<![A-Za-z])(sin|cos|tan|cot|sec|cosec|log|ln|exp)(?=[^A-Za-z]|[a-zA-Z]\b|$)", bare):
        found.append(_finding("function_italic", m.group()))

    for m in UPRIGHT.finditer(maths):
        letter = m.group(1).strip()
        if not re.fullmatch(r"[A-Za-z]", letter):
            continue
        before, after = maths[: m.start()].rstrip(), maths[m.end():].lstrip()
        if re.search(r"(\d|\\[,;:! ]|~|\}|\]|/)$", before) or re.search(r"[_^]\{?$", before):
            continue                                  # a unit after a number, or a label
        if re.match(r"(_\{?\w+\}?)?\s*(=|\\propto)", after):
            found.append(_finding("variable_upright", m.group()))

    for m in re.finditer(r"\\(?:text|mathrm)\s*\{([^{}]*)\}(_\{?\d+\}?)?\^\{?([+-])(\d)\}?", maths):
        inside, sub, sign = m.group(1).strip(), m.group(2), m.group(3)
        if sign == "+" or sub or inside not in UNITS and not re.search(r"[a-z]$", inside) and _atoms(inside):
            found.append(_finding("charge_order", m.group()))
    for m in re.finditer(r"[A-Z][a-z]?(_\{?\d+\}?)?\^\{?\+\d\}?", bare):
        found.append(_finding("charge_order", m.group()))

    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*\^\s*\{?([0o])\}?(?!\d)", maths):
        after = maths[m.end():]
        if m.group(2) == "o" or re.match(rf"\s*{GAP}*\s*(\\(text|mathrm)\{{\s*)?[CF]\b", after):
            found.append(_finding("degree_zero", m.group()))
        elif re.search(r"\\?(sin|cos|tan|cot|sec)\s*[({]?\s*$", maths[: m.start()]) or re.search(r"angle|inclin|rotat|bent|degree", sentence, re.I):
            found.append(_finding("degree_zero", m.group()))
        elif m.group(1) not in ("10", "2", "1"):
            found.append(_finding("degree_zero", m.group(), "check"))
    return found


def _check_prose(prose):
    found = []
    for m in re.finditer(rf"(?<![A-Za-z0-9.])\d+(?:\.\d+)?({LONG}|[{''.join(SHORT_UNITS)}])(?![A-Za-z0-9])", prose):
        found.append(_finding("unit_space", m.group(), "error" if m.group(1) in LONG_UNITS else "check"))
    for m in PROSE_FORMULA.finditer(prose):
        run = m.group()
        if not re.search(r"\d", run):
            continue
        atoms = re.findall(r"([A-Z][a-z]?)(\d*)", run)
        if not all(a in ELEMENTS for a, _ in atoms):
            continue
        if len(atoms) > 1 or atoms[0][0] in SINGLE_GASES and atoms[0][1] == "2":
            found.append(_finding("formula_digits", run))
    for m in re.finditer(r"(?<![A-Za-z])([A-Z][a-z]?)([+-]\d)(?!\d)", prose):
        if m.group(1) in ELEMENTS:
            found.append(_finding("charge_order", m.group(), "error" if m.group(2)[0] == "+" else "check"))
    return found


def check(text):
    """Returns a list of findings: type, where, level and message."""
    found = []
    for i, part in enumerate(re.split(r"(?<!\\)\$", text)):
        found += _check_maths(part, text) if i % 2 else _check_prose(part)
    return found


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if args[0] == "--file":
        with open(args[1], encoding="utf-8") as f:
            text = f.read()
    else:
        text = " ".join(args)
    found = check(text)
    for f in found:
        print(f"{f['level'].upper():5}  {f['where']}\n       {f['message']}")
    errors = sum(f["level"] == "error" for f in found)
    print(f"{errors} errors, {len(found) - errors} to check by hand")


if __name__ == "__main__":
    main()
