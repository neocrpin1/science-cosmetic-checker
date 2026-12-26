---
name: science-text-checker
description: Checks how physics and chemistry text is typeset - italic quantities, upright units and formulas, spaces before units, ion charges and degree signs. Use when someone asks to check or correct the formatting of science questions, notes or LaTeX.
---

# Science text checker

Find typesetting mistakes. Leave the science, the numbers and the wording alone.

## Steps

1. Run `python checker.py --file <file>` from the project folder. If it can't run, say so and check by reading.
2. Report each **error** it finds, unless the sentence shows it is wrong.
3. Decide each **check** from the meaning of the sentence. If the sentence doesn't settle it, ask.
4. Read the text once more for mistakes the checker can't see, such as an upright quantity in the middle of a formula.
5. Show a table: the original, what is wrong, the correction. Change the text only after the person agrees.

## Rules

| Item | Style | Example |
|---|---|---|
| Quantity or variable | Italic | `$F = ma$` |
| Unit | Upright, with a space after the number | `$5\,\text{kg}$` |
| Element or formula | Upright, numbers as subscripts | `$\text{H}_2\text{O}$` |
| Function | Upright | `$\sin\theta$` |
| Ion charge | Number, then sign | `$\text{Ca}^{2+}$` |
| Oxidation number | Sign, then number | +2 |
| Degrees | `^\circ`, never a zero | `$30^\circ$` |

## The same letter can mean two things

| Text | Meaning | Style |
|---|---|---|
| a rod $2\,\text{m}$ long | metres | Upright |
| a block of mass $2m$ | twice the mass | Italic |
| a force of $5\,\text{N}$ | newtons | Upright |
| $N = mg$ | normal force | Italic |

Look at what is being measured. A length needs metres; a mass can be a multiple of $m$.

## If the science looks wrong

Say so separately. Never correct an answer or a number as part of a formatting check.
