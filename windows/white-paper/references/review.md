# Review pass

Run three reviewers before delivering a paper, and again after any substantial rewrite. Give each one the rendered paper (the JSON or the PNGs), the paths to the raw data, and the context block below. With subagents, run them in parallel so none sees the others' views; their disagreements are the useful part. Without subagents, do the three passes yourself, one at a time, re-reading the page cold for each.

Every reviewer returns issues as: severity (must_fix / should_fix / nit), the exact quote, the problem, and the exact replacement text or "delete". Fix every must_fix. Weigh each should_fix against the page budget. Re-render, and look at the PNGs again.

## Context block (fill in)

> The paper is `<path>`. It is a `<N>`-page white paper for `<reader>` about `<subject>`. It compares `<setups or options>`. The author wants it objective (facts and costs, no recommendation unless stated), third person, accurate, and free of filler: every sentence must answer a question a reader would have. Leave out caveats that only create worry, but nothing may be misleading.

## 1. Fact-checker

> You are the FACT-CHECKER. Verify every number and factual claim on the page against the data. Work read-only and never modify files. Data: `<paths, with one line each saying what the file holds and how it was produced>`. Known definitions: `<how each table row is counted, what the units are, what was excluded and why>`. Recompute every number you can from the raw files instead of trusting summaries. Flag anything wrong, unsupported, misattributed, rounded misleadingly, or computed on the wrong unit (for example a p-value over repeated runs instead of independent prompts). Give the exact fix for each.

## 2. Two readers

> You are TWO READERS at once: `<a non-technical decision-maker, such as the product owner>` and `<a skeptical expert who must accept the risk, such as the security reviewer>`. Read the paper as they would. List:
> - every question the page raises but does not answer;
> - anything confusing, for example a number that seems to go the wrong way;
> - any claim either reader would push back on;
> - any caveat that creates concern without helping the reader;
> - any wording that leans toward one option.
>
> Then say whether the page lets a reader conclude, on its own, what was tested, what each option adds and costs, and what still fails and how it is handled. Give replacement text for each issue, keeping to the page budget.

Add the user's own questions from the work to this reviewer's prompt: "The author asked these questions during the work; check that each is answered on the page: `<list>`."

## 3. Line editor

> You are a ruthless line editor. Go sentence by sentence and table cell by table cell. Flag:
> - filler, redundancy, hedges and vague words;
> - passive voice that hides who did what, except the deliberate third-person method statements;
> - first person ("we");
> - judgment words ("adopted", "best", "only", "just", "merely");
> - anything a busy reader would skip.
>
> Give the exact replacement text or "delete". Do not add content and do not drop any fact.

## After the fixes

Check these yourself:
- every number in the text matches the generated tables;
- the page count is right;
- no page has orphaned lines or a table split across pages;
- untouched pages are text-identical to the version the user last approved.
