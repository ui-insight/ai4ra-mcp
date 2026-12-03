# Budget CFR Check

Checks a budget spreadsheet's formulas against 2 CFR 200, the Uniform Guidance, as fetched from the eCFR, and reports a finding for each line that disagrees with it: an F&A line whose base takes equipment, participant support or a subaward's whole amount past the cap in the definition of modified total direct costs; an equipment or supplies line on the wrong side of the definition of equipment; a stated equipment threshold above it. Report-only and client-neutral: the findings are in the reply, so the same check works in any MCP client; putting a finding on its cell is a client's placement skill.

**Version:** 0.1.0 · **Category:** review · **Status:** experimental · **Output:** findings

## Why a second check

`cfr-check` holds each sentence of a passage to a fetched clause. A budget is not a run of sentences: what its F&A line does depends on the cells its formula takes, and `B25: $313,769 = B24*0.56` has nothing to number as a sentence. The rules the formulas must follow are in 2 CFR 200 all the same, so the method sits here beside `cfr-check`, the same in every client (#65).

## Inputs

The budget as lines, one for each cell that holds something, each opening with its address. A text cell is its address and its text. A number or formula carries its labels (the nearest text to its left in the row, the nearest text above it in the column), then its value, and a formula follows with each reference labelled:

```
B14 · D. EQUIPMENT · Year 1 (FY27): $195,000 = SUM(B15:B17 (Ecotron Chamber System to Data Acquisition System))
B24 · H. TOTAL DIRECT COSTS · Year 1 (FY27): $560,302 = B6 (Principal Investigator)+…+B14 (D. EQUIPMENT)+B19 (F. PARTICIPANT SUPPORT)+…+B23 (Subaward (WSU collaboration))
B25 · I. INDIRECT COSTS (F&A) · Year 1 (FY27): $313,769 = B24 (H. TOTAL DIRECT COSTS)*0.56
A32: Equipment threshold $1,000 per unit (per APM 45.08)
```

The current rules are used unless the request names a date. As an MCP prompt it takes two optional arguments, `budget` and `date`, appended to the text when given; fetched through `ecfr_guide` or as a file it is the text alone and the client supplies the budget.

The skill needs `ecfr_get_regulation`, and `ecfr_search` only when a term it needs is missing from the outline of 200.1. It reads the definitions in 200.1 by their offsets (Modified Total Direct Cost; Equipment and Supply), one round of calls, and only the terms a line needs.

## Outputs

`cfr-check`'s findings form, unchanged, so a client that reads one reads both. The `Statement:` is the opening of the line that would change, from its address through its value (the F&A line for a base that takes equipment), so a client can place the finding on that cell. One finding per line; a problem in every year is a finding on each year's line. A closing as in `cfr-check`: the date the rules were read as of, the definitions fetched, and `not checked:` lines for lines whose rule could not be fetched.

The check states no rate: whether 0.56 is the right rate is the institution's rate agreement, not 2 CFR 200 (`budget-policy-check` on the `uidaho` server). The equipment threshold in 200.1 is the lesser of the recipient's capitalization level and the definition's own figure, so an equipment line below that figure is a finding only when no line of the budget states a threshold at or below its unit cost, and a stated threshold below the figure is not one.

## Nothing from memory

No definition is cited and no clause quoted unless it was fetched in the turn. A line whose rule could not be fetched is reported as not checked.

## Evals

See [`evals/`](evals/). None yet.
