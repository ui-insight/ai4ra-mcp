# Changelog

Versions follow semver: MAJOR for output-contract breaks, MINOR for backward-compatible additions, PATCH for wording or clarity.

## [0.1.0] — 2026-12-03

- First version (#66): a budget's F&A rate and base, fringe rates and cost share against the rate agreement, the consolidated fringe rates by fiscal year and APM 45.08, in `policy-check`'s findings form. The budget comes as lines, one for each cell, each with its address, labels, value and labelled formula; a rate is a multiplier, applied to the cells the part of the formula it multiplies takes. A column's fiscal year is its label's. Once its rate document is read an F&A or fringe line ends as a finding or as nothing. A fringe rate is held to a class only where the rows' labels name one (a student, or not), since the page assigns classes by employee class codes a budget does not show. A finding's Statement is the opening of the line that would change, from its address through its value.
