# Changelog

Versions follow semver: MAJOR for output-contract breaks, MINOR for backward-compatible additions, PATCH for wording or clarity.

## [0.1.0] — 2026-12-03

- First version (#65): a budget's formulas against 2 CFR 200 as fetched, in `cfr-check`'s findings form. The budget comes as lines, one for each cell, each with its address, labels, value and labelled formula; a line is numbered when this check can hold it (an F&A line, an equipment or supplies line with a unit cost, a stated equipment threshold), and its references are followed to the lines with no formula. The definitions in 200.1 are read by their outline's offsets (MTDC; Equipment and Supply); a term missing from the outline is searched for once. A finding's Statement is the opening of the line that would change, from its address through its value. Equipment below the definition's figure is a condition the budget does not show (the capitalization level), unless a line states a threshold at or below its unit cost. No rate is checked: that is the institution's rate agreement.
