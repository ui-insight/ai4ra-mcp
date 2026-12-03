# Budget Policy Check

Checks a budget spreadsheet's rates and cost share against the University of Idaho's own documents, as fetched: the F&A multiplier and base against the rate agreement, each fringe multiplier against the consolidated fringe rate for its class and fiscal year, and a cost-share line or note against APM 45.08. Reports a finding for each line that disagrees. Report-only and client-neutral: the findings are in the reply; putting a finding on its cell is a client's placement skill.

**Version:** 0.1.0 · **Category:** review · **Status:** experimental · **Output:** findings

## Why a second check

A budget's rates live in its formulas, not in sentences: `B25: $313,769 = B24*0.56` says 56% without the word, and `B13 = SUM(B6:B7)*0.295+…` applies three fringe rates to three groups of people. `policy-check` numbers sentences and has none of these to number. The figures they must match are the university's own, so the method sits here beside `policy-check`, usable from any client (#66).

## Inputs

The budget as lines, one for each cell that holds something, each opening with its address, in the same form as `budget-cfr-check` on the `ecfr` server:

```
B13 · C. FRINGE BENEFITS · Year 1 (FY27): $64,202 = SUM(B6:B7 (Principal Investigator to Co-Investigator))*0.295+SUM(B9 (Postdoctoral Research Associate),B12 (Research Technician))*0.367+SUM(B10:B11 (Graduate Research Assistant to Undergraduate Assistants (2)))*0.032
B25 · I. INDIRECT COSTS (F&A) · Year 1 (FY27): $313,769 = B24 (H. TOTAL DIRECT COSTS)*0.56
A38: Cost share: 25% institutional match included in Y1
```

As an MCP prompt it takes one optional argument, `budget`, appended to the text when given; fetched through `uidaho_guide` or as a file it is the text alone.

The skill needs `uidaho_rates` (`fa` for an F&A line, `fringe` for a fringe line) and `uidaho_guidance_get` (APM 45.08, read by section for a cost-share line), each only when the budget has a line it is for, in one round of calls.

## Outputs

`policy-check`'s findings form, unchanged. The `Statement:` is the opening of the line that would change, from its address through its value. One finding per line; a rate wrong in every year is a finding on each year's line. The F&A rate is the agreement's for the type and location the budget names (on-campus organized research where it names none) in the period that holds the column's fiscal year; a fringe rate is the page's for the column's fiscal year. Once its rate document is read, an F&A or fringe line ends as a finding or as nothing, never as not checked. A fringe rate is held to a class only where the rows' labels name one (a student, or not a student): the page assigns classes by employee class codes a budget does not show.

## Nothing from memory

No rate is stated and no clause quoted unless it was fetched in the turn. A line whose document could not be read is reported as not checked.

## Evals

See [`evals/`](evals/). None yet.
