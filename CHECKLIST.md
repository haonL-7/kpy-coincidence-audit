# Checklist — before submission and before archiving

Written after the audit behind this repository, where each item below cost a
round of work at least once. Keep it next to the code, not in a notebook.

## Before submitting a manuscript

- [ ] Abstract length against the target journal's limit, counted the way the journal counts it.
- [ ] Every table and figure is cited in the text, and every citation has a table or figure.
- [ ] Figure and table numbering is continuous; no number survives from an earlier layout.
- [ ] Reference numbers follow first appearance in the text, and the list was rebuilt after any move.
- [ ] Every count in the abstract, the results and a table caption agrees with the table body.
- [ ] Every universal claim ("none of the N", "no paper", "0 of 9") can be counted from a deposited table.
- [ ] Each count names its basis next to it (C1 of 19), so a reader can recount.
- [ ] Author block, corresponding author, ORCIDs and funding match what the submission system holds.
- [ ] Every DOI cited in the data-availability statement resolves.
- [ ] Outcome definitions are written as formulas, and hold at the extremes (a proportion that must be 100% is a sign of a wrong definition).

## Before archiving a release

- [ ] Extract the tag into an empty directory and run every offline entry point there.
- [ ] Extracting without the local extras still reproduces the tables; scripts that need raw inputs say so and refuse without them.
- [ ] Every script that writes a file validates its inputs first and exits without writing when they are incomplete.
- [ ] Writes go through a temporary file and `os.replace`, so a failure cannot leave half a table.
- [ ] No copyright-restricted material, no internal notes, no superseded figures.
- [ ] README title, author list and version match the manuscript and the citation file.
- [ ] `CITATION.cff` carries every author with the correct spelling and ORCID.
- [ ] Verification scripts expect the current values, not the values from an earlier revision.
- [ ] If the release only reorganises files, the description says so and states that no number changed.
- [ ] The release is a GitHub **release**, not only a tag, if the deposit service archives releases.
- [ ] Concept DOI for general citation, version DOI for exact reproduction; both appear where relevant.

## When more than one person codes or judges

- [ ] The codebook is frozen and dated before coding starts.
- [ ] Both coders code the same records without seeing each other's sheet.
- [ ] Labels are hashed and frozen before any discussion.
- [ ] Disagreements are logged per cell with the reason and who adjudicated.
- [ ] The adjudicator is not the author of the rule patch.
- [ ] Agreement statistics match the data: with few items or skewed marginals, report raw agreement and the disagreement list instead of kappa.
- [ ] Missing data and structural non-applicability are different codes, and neither inflates the denominator.

## When a generator writes into a document

- [ ] The document is either generated or hand-edited, never both.
- [ ] Any caption or boilerplate the generator writes lives in the generator, not in the document.
- [ ] After any hand edit, the generator's literal is updated in the same commit.
- [ ] Regenerating twice in a row leaves the document byte-identical.

## Working with a second agent or a second pair of eyes

- [ ] Before editing, confirm which file is current (modification time and hash).
- [ ] Distinguish what was verified from what is judgement, in writing.
- [ ] When quoting someone else's recommendation, check the original before agreeing.
- [ ] Never claim "no conflict of interest verified"; say "none known to us".
