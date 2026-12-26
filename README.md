# Science text checker

Finds formatting mistakes in physics and chemistry text before it is printed.

In `F = ma`, the *m* is mass, so it is italic. In `5 m`, the m is metres, so it is upright. Mistakes like this are small and easy to miss when you check hundreds of questions by eye.

```
$ python checker.py 'A mass of $5kg$ is pulled with $\text{F} = 10\,\text{N}$ in H2SO4.'
ERROR  5kg
       Unit is in italic maths letters. Set it upright, e.g. \text{kg}.
ERROR  5kg
       No space between the number and its unit.
ERROR  \text{F}
       Quantity is upright. Quantities are italic.
ERROR  H2SO4
       Numbers in the formula are not subscripts.
4 errors, 0 to check by hand
```

## What it checks

| Mistake | Wrong | Right |
|---|---|---|
| Italic unit | `$5\,kg$` | `$5\,\text{kg}$` |
| No space before the unit | `$5\text{kg}$` | `$5\,\text{kg}$` |
| Italic formula | `$H_2O$` | `$\text{H}_2\text{O}$` |
| No subscripts | `H2SO4` | `$\text{H}_2\text{SO}_4$` |
| Italic function | `$sin\theta$` | `$\sin\theta$` |
| Upright quantity | `$\text{F} = ma$` | `$F = ma$` |
| Charge the wrong way round | `$\text{Ca}^{+2}$` | `$\text{Ca}^{2+}$` |
| Zero as a degree sign | `$30^0$` | `$30^\circ$` |

## It asks when it isn't sure

`$2m$` can mean two metres or twice the mass. Rules alone can't tell, so the checker marks it **check** and leaves the decision to a person.

The [skill](skill/SKILL.md) gives an AI assistant such as Claude the same rules. It runs the checker first, then settles those cases from the meaning of the sentence, and changes nothing until you agree.

## Results

Tested on 87 short texts containing 64 mistakes. 31 of the texts were correct, many of them chosen to look suspicious.

**When it reported an error, it was right every time: 53 out of 53.**

| | Count |
|---|---|
| Errors reported that were real | **53 of 53 (100%)** |
| Mistakes found or passed to a person | **60 of 64 (94%)** |
| Mistakes found without help | 53 of 64 (83%) |
| Missed | 4 of 64 |
| Correct texts it asked about | 6 of 31 |

These texts were written before the checker first ran, and it was not changed after seeing the score. They were made for this project, so real books may give a different result. The skill has not been measured yet.

**What it misses:** an upright quantity in the middle of a formula, like `$p = \text{m}v$`, and a missing space when it isn't sure that the letter is a unit.

## Run it

Needs Python 3.9 or later and nothing else.

```
python checker.py --file question.txt
python evaluate.py
python -m unittest -v
```

To use the skill in Claude Code, copy `skill/SKILL.md` to `.claude/skills/science-text-checker/` in this folder.

## Rules used

The style follows the [SI Brochure](https://www.bipm.org/en/publications/si-brochure) and the IUPAC Green Book: quantities are italic, units and chemical symbols are upright.

MIT licence.
