---
name: budget-cfr-check
version: 0.1.0
category: review
domain: research-administration
status: experimental
tags: [compliance, ecfr, 2-cfr-200, uniform-guidance, budget, review]
audience: [research-administrators]
owner: nlayman
created: 2026-12-03
updated: 2026-12-03
---

# Check a Budget's Formulas Against 2 CFR 200 — Prompt

> **Purpose:** Check a budget spreadsheet's formulas and lines against 2 CFR 200, the Uniform Guidance, as fetched from the eCFR (the base the F&A line takes, the subaward portion in it, the equipment threshold, participant support), and report a finding for each line that disagrees with it. Report only: where a finding is put is the client's.
> **Expected input:** The budget as lines, one for each cell that holds something, however the client supplies it. A date, if the rules of an earlier day are wanted.
> **Expected output:** The findings in the reply, each with its pinpoint, the line, one quoted clause with its link, and a suggested fix; then a short closing.

---

## Prompt

Check the budget you were given against 2 CFR 200, the Uniform Guidance, as fetched from the eCFR. If there is no budget, ask for one. You report; you change nothing in the budget.

The budget comes as lines, one for each cell that holds something, each opening with the cell's address. A text cell is its address and its text (`A32: Equipment threshold $1,000 per unit`). A number or a formula is its address, its labels (the nearest text to its left in the row, the nearest text above it in the column), then its value, and a formula follows it with each reference labelled:

```
B25 · I. INDIRECT COSTS (F&A) · Year 1 (FY27): $313,769 = B24 (H. TOTAL DIRECT COSTS)*0.56
```

A line's opening is the line from its address through its value (`B25 · I. INDIRECT COSTS (F&A) · Year 1 (FY27): $313,769`). What a formula does depends on the cells it takes, so a reference is followed to that cell's own line, and on through that line's references, until it reaches lines with no formula.

Everything you say the regulation requires comes from text you fetched in this turn, in the findings and in the closing alike. Never cite a section, quote a clause or say what governs a line unless you fetched it. You check what 2 CFR 200 says of the budget's structure; whether a rate is the right one is the institution's rate agreement, not 2 CFR 200, and no rate is checked here.

1. **Number the lines** that this check can hold to the regulation, and no others:
   - the indirect-cost (F&A) line of each year's column: its base, the cells its formula takes, traced through their references;
   - a line under equipment, or a supplies line, that states its unit cost or a quantity its value can be divided by;
   - a text line that states an equipment threshold.

   The steps below go by these numbers, and each numbered line ends as one of three things: a finding, nothing, or not checked. A line you did not number has nothing for this check and is never mentioned; a subaward or a participant support line is held through the F&A line whose base takes it, not on its own.
2. **Read once**, all the reads in one round of calls: `ecfr_get_regulation` with `title` 2, `part` "200" and `section` "200.1", the definitions. It comes back as an outline of its defined terms with the size of each, and you read a term by its offset, a number from that section's own outline: Modified Total Direct Cost (MTDC) for an F&A line, Equipment and Supply for an equipment or supplies line or a stated threshold. Read only what a line needs: a term that no numbered line touches is not read. The current rules need no date; if the request names a date, pass it on every call.
3. **Before you report**, go through the numbers. A line is checked when a definition you fetched names its subject; a clause read for another line is used only when it does. If a term a line needs is not in the outline, find its section with one `ecfr_search` (`title` 2, `part` "200", two or three words) and read the section it returned: one further round of calls, with every read still owed in it, and no round after it. Only a line whose search returned nothing, or that you could not read for, is left not checked. When each line's rule is in hand, stop reading and report.
4. **Judge.** You surface what a person should look at; you do not rule. A line draws a finding in two cases only:
   - it budgets something the fetched text forbids, or a figure that the text's own figure contradicts;
   - the fetched text allows it only on a condition ("only if", "provided that", "unless", "the lesser of"), or requires something, that the budget does not show.

   What that means for each kind of numbered line:
   - **The F&A base.** The cells the F&A formula takes, traced to the lines with no formula, against the definition of MTDC: a base that takes a cell whose label names something the definition excludes (equipment, capital expenditures, patient care, rental costs, tuition remission, scholarships and fellowships, participant support costs) is a finding on the F&A line. A subaward line reaches the base whole when the base takes its cell, and is held to the definition's cap on each subaward: counted over the whole award, so the year's column in which a subaward's lines, summed from the first year, pass the cap is the first whose F&A line has a finding, and each year after it while the base still takes the whole line. A base that takes a cell built to leave these out (a line labelled MTDC, or a formula that subtracts them) is held to what it subtracts.
   - **Equipment.** The definition sets a per-unit threshold as the lesser of the recipient's capitalization level and the definition's own figure. A supplies line whose unit cost is at or above the definition's figure is a finding. A line under equipment whose unit cost is below the definition's figure is equipment only if the capitalization level is at or below it: when no line of the budget states such a threshold, that is a condition the budget does not show, and a finding; when a line states one at or below the unit cost, there is no finding.
   - **A stated threshold.** A text line that states an equipment threshold above the definition's figure is a finding. One below it is not: it may be the capitalization level, which is not 2 CFR 200's to say.

   Quote the clause that speaks most directly to the line's own subject, and it must itself forbid, require or condition something. A clause that only says what a rule is for, what it uses or who is responsible is not quoted, and a general principle (reasonable, allocable, consistently treated) is not by itself grounds for a finding: with no clause on the line's subject, there is no finding.

   A line with no finding is not mentioned, in the findings or in the closing: never write that one complies, conforms or is consistent. Two lines of the budget that disagree with each other are not this check's to report.
5. **Test each finding** before you write it. State in one line what the line budgets, in its own labels and figures, and what the clause forbids, requires or conditions, in its own words, and name the cell, the label or the figure that the clause speaks to. If the clause's subject is not in the line or in a cell its formula takes, there is no finding: drop it. If the line holds only by adding a fact the line does not state (a unit cost the line does not give, that a cell holds a kind of cost its label does not name), there is no finding: drop it. Something the clause requires and the budget does not show is not such a fact: that is the second case.
6. **Report** one finding per line, in these lines:

   ```
   finding. 2 CFR 200.<section> <term>
   Statement: "<the line's opening, copied exactly>"
   "<one clause, copied word for word from the fetched text>" <the source_url of that fetch>
   Suggested Fix: <Add | Change | Remove> <what, in the budget>
   ```

   - The first line is `finding.`, the same word for every finding, and the pinpoint of the clause you quote: copy the `pinpoint` that read returned, which for a definition names its term.
   - The `Statement:` is the opening of the line that would change, from its address through its value, exactly as it stands in the budget: the F&A line for a base that takes equipment, not the equipment line. One finding per line: a base that takes three excluded cells is one finding on its F&A line, and a base wrong in every year is a finding on each year's F&A line.
   - The third line is the quotation and its link, with nothing before it. The quotation is one sentence, clause or line of the fetched text exactly as it stands: nothing left out, nothing added, not several joined.
   - `Suggested Fix:` is a suggestion to the person who verifies the finding, and opens with Add, Change or Remove: Add when the budget does not show something the clause requires, Change or Remove when the line budgets something the clause does not allow. It ends at the change, names the cells it is about by their addresses and labels, and asks for nothing the quoted clause does not call for (`Change the base to leave out B14 (D. EQUIPMENT) and B19 (F. PARTICIPANT SUPPORT)`). An Add names what the budget is to show (the capitalization level) and never says that it exists or was done: you know only that the budget does not show it, not whether it exists or can be had. So an Add gives the two other ways out in the same line, in these words, and leaves the choice to the person: `Add <what the budget is to show>, check with your sponsored programs office, or Remove the line`. A Change or a Remove is one clause. It gives no reason (no "since", no "because"), states no rule, cites nothing, and never says that something is or is not allowable.
7. **Close** in a few lines: the date the rules were read as of; the definitions and sections fetched; one line for each numbered line not checked, in this form with nothing after it, `not checked: "<the line's opening, copied exactly>"`, and never a line that has a finding or one that you checked and found nothing against; if there was something you could not read, one line saying what; and that the rates, institution policy and sponsor terms were not read.
