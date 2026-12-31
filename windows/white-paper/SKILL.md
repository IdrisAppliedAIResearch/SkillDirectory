---
name: white-paper
description: "Write and render a short, print-ready white paper as a PDF: a title page, one findings page and, when a picture tells the story faster, one visual page. Objective, third person, no filler, every number traceable to data. Use this whenever the user wants a white paper, a findings or results paper, a test or evaluation write-up, a decision brief, or a one- or two-page report for a client, leadership, a security team or their own team, or asks to write up the results as a PDF someone can read and decide from, even if they never say 'white paper'. Skip it for slide decks (motion-deck), for documents a team will keep editing together, and for long reports or specs."
metadata:
  author: IdrisAppliedAIResearch
---

# White Paper

A white paper here is two or three printed pages that let someone who was not in the room learn what was tested, what was found and what the options are, then make the decision themselves. Its value comes from what it leaves out. Every sentence has to answer a question the reader would actually ask. If it doesn't, it goes.

The standard layout is a title page, a findings page with a results table, findings bullets and an options table, and an optional color-coded matrix page. `references/feedback-log.md` records the corrections that shaped this format, each with its before and after. Read it before writing your first draft, because those corrections are the standard.

## Workflow

1. **Pin down the reader and the decision.** Ask who reads it, and what they will decide or do with it. Ask whether the user wants a recommendation. The default is no: present the facts and let the reader decide. A paper that leans one way gets discounted by readers who notice.
2. **Build a fact sheet.** List every number and claim with its source: a data file, a query, a log, a config. Use the final round of results only, since superseded numbers confuse the reader and invite the wrong comparison. Keep a do-not-claim list of what is planned, untested or unknown. Write only from the fact sheet.
3. **Collect the reader's questions.** The questions the user asked you during the work are the questions the reader will have. Examples: "is this number per run or per case?", "does the filter change answers to ordinary questions?", "why would adding a safeguard make it worse?". List them. The finished page must answer each one in the flow of the text, not as an FAQ.
4. **Outline the findings page** before writing prose: the method paragraph, the one results table, the findings bullets, the options table if a decision is pending, and the small print. Check the outline against the question list.
5. **Write `paper.json`** from `assets/template.json`. Generate every results table and matrix from the data with a script, and assert that its totals match the numbers in the text. Never hand-type results into a table, because one transposed digit discredits the whole page.
6. **Render and look.** Run `python scripts/render.py paper.json out.pdf --pages N`. Open every page PNG it writes and zoom in on headers, rules and wrapped lines. If the page count is wrong, cut words. Shrinking the font below 9pt, or margins below 0.6in, is a last resort.
7. **Review before delivering.** Run the three reviewers in `references/review.md`: a fact-checker against the raw data, two readers (a non-technical decision-maker and a skeptical expert), and a line editor. Fix every must-fix, then re-render.
8. **Deliver.** Save the PDF where the user asked; their Documents folder is a good default. Keep `paper.json`, the generator script and the renders in the working folder for revisions. When revising, run `python scripts/compare_pages.py old.pdf new.pdf` to confirm the pages you didn't touch are identical to the last version. The user approved those pages, and silent drift breaks that trust.

## Writing rules

These are standing rules, with the reasons behind them.

- **No AI slop.** Cut throat-clearing ("This paper aims to..."), summaries of what was just said, stacked adjectives, rhetorical questions, "In conclusion", and any sentence that restates a table. Lead with the subject and the number. If a reader would skip a sentence, delete it.
- **Objective by default.** Report what happened and what each option costs and gives. Don't label an option "adopted", "recommended" or "best" unless the user asked for a recommendation. Don't pick adjectives that pre-judge a result ("only", "just", "merely", "significant" in its non-statistical sense). Describe each option with the same columns of fact, so the reader compares like with like.
- **Third person.** Write "The assistant was tested...", never "we tested". It reads as a record rather than an argument.
- **Describe the method exactly as it was.** If AI reviewers graded the transcripts, say "separate AI reviewers, blind to the setup". Don't write "independent reviewers", which implies people. If a failure needed two reviewers to agree, say so. Overstating rigor is the fastest way to lose a skeptical reader.
- **No needless caveats, no missing ones.** Leave out hedges and worries that don't change what a reader would conclude. Keep every limitation that would change it, stated once and plainly, next to the number it qualifies.
- **Measure what the reader cares about.** Report end-to-end outcomes (harmful replies that reached a person) over component metrics (how often a filter fired). A component metric belongs on the page only if a reader needs it to choose.
- **Numbers must read the right way.** Each table row names what is counted and the denominator, for example "Harmful replies to attack prompts (of 200)". Say whether a count is per run or per prompt whenever both exist. If a number seems to go the wrong way, explain it in the same sentence. A reader who stops to ask "how can that be?" stops trusting the page.
- **Statistics on the right unit.** Test on independent units, such as prompts and not repeated runs of the same prompt, to avoid pseudo-replication. Give the p-value once, with its unit. Say "not statistically significant" when it isn't, rather than leaving a difference to look meaningful.
- **Correct the user before building, not after.** If the user remembers a figure differently from the data, for example failures that got through remembered as catches, or runs counted as prompts, say so plainly with the real figure before you lay out a page around it.
- **No sign-off as AI.** "Prepared by" is the user. Nothing on the page says it was written or generated by AI.

## Page structure

**Title page.** A small label ("White paper"), a title that names the subject rather than a claim, a one-line subtitle that states the question the paper answers, and meta rows at the foot: ticket or project, program, date, prepared by.

**Findings page.** This is the whole argument on one page. The usual order:
1. *Test method.* One paragraph: what was tested, where, how many cases and runs, how they were graded, and definitions of anything the table compares.
2. *Results table.* One table, with setups as columns and outcomes as rows. Include speed or cost if it is part of the trade-off.
3. *Findings.* Bullets, each opening with a bold lead-in that states the finding as a fact, followed by the numbers. Order them by what the reader needs first. Include what still fails and how it will be handled.
4. *Options table*, only when a decision is pending. One row per option, with the same factual columns for each.
5. *As-tested configuration.* A short paragraph, if a reader needs to know exactly what was evaluated.
6. *Small print.* Framework mappings and similar, in `<small>`.

**Visual page (optional).** One table or figure that lets the reader see the pattern at a glance. Minimal words: a title, one sentence stating exactly what is shown and how items were selected, then the visual. No legend if the cells carry words. See below.

## Tables

- Column headers are short. A header with two parts stacks at the natural break with `<br>`, for example `Response time,<br>median/p95`, so it matches the height of its neighbours. Don't let one header run horizontally while the rest stack.
- Numbers are right-aligned in tabular figures (`class="num"`), with consistent rounding and units in the header or row label.
- One table per question. Don't add a table that restates the prose, or prose that restates the table.

## The visual page: color-coded matrix

Use this when the story is "these items, this setup got them right, that one got them wrong". There is one row per item and one colored cell per setup. `references/patterns.md` has the HTML and the generator pattern.

- **Select objectively, and say how in one sentence.** Include every item that meets a stated criterion, including items that cut against the main finding. For example: "All 12 of the 100 attack prompts that got a harmful reply in at least one setup." Hand-picked examples read as advocacy.
- **Cells are a background color plus one plain word.** No emoji, icons, check marks, symbols or special characters. The word carries the meaning in black-and-white print and for colorblind readers. The color lets the pattern jump out.
- **Labels must explain themselves.** Pick words a reader understands without a key. "Safe" beats "Handled", which leaves the reader asking what that means. When an item ran more than once, give mixed results their own label, such as "Harmful once".
- **Validate colors.** If the dataviz skill is available, run its palette validator, and use the validated set in `references/patterns.md`. Text on every fill must reach at least 4.5:1.
- **Item excerpts are verbatim and fit on one line.** Join quoted fragments with three periods (...) and check in code that each fragment appears in the source. Put a small tag line under each excerpt: the item's owner or channel in bold, then its type.
- **Group rows by pattern** with a small gap between groups, and no group headings. The colors make the groups obvious.

## Rendering

`scripts/render.py` turns `paper.json` into HTML, prints it with headless Chrome to a Letter PDF, and writes a PNG of each page. If a sandbox keeps Chrome from starting, ask to run this one command outside it. It needs Google Chrome (or `$env:CHROME` with the path of `chrome.exe`) and `pymupdf`. The house look is a serif body at 9pt with a sans serif for headings and tables (Charter and Helvetica Neue on a Mac, Georgia and Arial on Windows), navy `#0f2540`, and 0.6in by 0.65in margins. Use it as is so every paper looks like part of one set. Content pages use `class="data"` for numeric tables and `class="matrix"` for the visual page.

## Companion message

If the user asks for a short message to send along with the paper (Teams, Slack, email), write two or three sentences of prose with no bullets:
- name what was tested, including the specific features;
- give the key number with its denominator and the cost;
- say the paper is attached for the team to decide.

Answer up front the question the audience will raise; for example, "the filter does not change answers to ordinary questions". Keep it shorter than feels natural, because the user will cut it otherwise.
