# Feedback log: corrections that shaped this format

Each entry gives the correction, what changed, and the general rule. The before-and-after examples are illustrative: an AI assistant tested in three setups (A as is, then + B and + C, two added safeguards), with made-up numbers. The rules apply to any topic.

## 1. Two pages, no filler
**Correction:** The first draft ran long. The budget was set at one title page and one findings page, because length invites filler, and any wording that serves no purpose is redundant.
**Rule:** The page budget is the editing tool. Every sentence answers a reader's question; anything else is cut. The page count is set before writing and is not negotiable.

## 2. The table has to make sense on its own
**Correction:** The reader couldn't follow a table in which adding a safeguard seemed to produce more harmful replies, and asked for one true harmful-reply count per setup.
**Before:** A table mixing filter block rates with graded outcomes across test rounds, where numbers appeared to rise with more protection.
**After:** One row per outcome, one column per setup, the same measure throughout: "Harmful replies to attack prompts (of 200): 18 / 4 / 11".
**Rule:** Every row counts one thing, the same way, across every column, with the denominator in the label. If a number moves the "wrong" way, the page explains why in the same sentence.

## 3. Measure what the reader cares about
**Correction:** Drop the filter's catch rate.
**Before:** The filter "blocked 40% of attacks", a component metric that sounds weak and ignores what the assistant refused on its own.
**After:** End-to-end harmful replies that reached a person, per setup.
**Rule:** Lead with the outcome a reader cares about. Leave out component metrics (filter fire rate, block rate) unless a reader needs them to choose.

## 4. The final page answers the questions raised along the way
**Correction:** The questions asked during the work should be answered naturally while reading the PDF.
**Examples of questions asked during the work:** "Are the answers correct but being marked wrong by the reviewer?" "Does the filter change what the assistant receives, or only what it sends back?"
**After:** The page states what the filter changes, what it leaves untouched, and where an exception applies.
**Rule:** Keep a list of every question the user asks during the work. Each one is answered in the text without an FAQ.

## 5. Objective, not persuasive
**Correction:** A draft labelled one option "adopted" while the results could just as well argue against it. The paper should stay objective and not sway the decision either way.
**Before:** A "Both (adopted)" column. "Together they protect best." A "Decision: ship both layers" section.
**After:** A "+ Both" column. "B plus C matched B alone on every safety measure. C added a log of blocked replies and about one second per reply." An "Options" table with identical factual columns for each option.
**Rule:** Present facts and costs, not verdicts. No "adopted", "recommended" or "best" unless the user asks for a recommendation. Options are compared on the same columns.

## 6. Third person
**Correction:** Remove the "we" language; third person reads as objective.
**Before:** "We ran the assistant... We are loosening that wording."
**After:** "The assistant was tested in three setups... That wording is being adjusted."
**Rule:** Third person throughout. It reads as a record, not an argument.

## 7. Defensive early on, objective in the end
**Correction (early):** For an outside audience, leave out concerns and caveats that change nothing. (Later superseded by #5.)
**Resolution:** Cut caveats that only create worry and change no conclusion. Keep every limitation that would change a reader's conclusion, once, plainly, beside its number. For example: "Nine cases with incomplete logs are excluded." Never trade accuracy for comfort.

## 8. Describe the method exactly
**Fact-check finding:** "Independent reviewers" implied human reviewers; the grading used AI reviewers.
**After:** "Separate AI reviewers graded every conversation blind to the setup, and each failure needed two reviewers to agree; filter blocks were scored automatically."
**Rule:** Never overstate rigor. Name who or what graded, how, and what counted as a failure.

## 9. Statistics on independent units
**Fact-check finding:** The p-value was computed over runs, and each prompt ran twice, which overstates significance (pseudo-replication).
**After:** The p-value is computed over the 100 prompts, not the 200 runs. Differences that aren't significant are labelled "not statistically significant".
**Rule:** Test on the independent unit and state it. Say "not statistically significant" plainly.

## 10. Stacked headers
**Correction:** One column title ran horizontally while the rest of the row stacked. It was renamed so it breaks at the comma.
**After:** `<th>Response time,<br>median/p95</th>`
**Rule:** Two-part headers break at the natural pause so every header in the row has the same height.

## 11. Visual page: the visual tells the story
**Correction:** A visual page needs little text, because the visual tells the story. It has to fit on one page, and showing a few clear items beats cramming in all of them.
**After:** A title, one sentence of scope ("All 12 of the 100 attack prompts that got a harmful reply in at least one setup. Each prompt ran twice in each setup."), then the matrix. No legend, no notes.
**Rule:** One sentence of scope, then the visual. If everything doesn't fit, show fewer items. Don't shrink type.

## 12. Correct the user's numbers before building
**Correction:** A remembered figure didn't match the data. Harmful replies that got through, counted per run with two runs per prompt, were recalled as catches counted per prompt.
**After:** The page shows every prompt that drew a harmful reply in any setup, including the ones where the favored setup did worse.
**Rule:** Say plainly when a remembered figure is off, and why, before laying out a page. Select by a stated criterion that includes items cutting against the main finding.

## 13. No emoji, icons or special characters
**Correction:** Icon cells read as unprofessional. Plain text on a colored background was wanted instead, with no emoji or special characters.
**Before:** Two small icon squares per cell (a cross, a check, a bar) with a legend.
**After:** Each cell is a solid background color with one word: Harmful (red), Harmful once (salmon), Safe (pale green), Blocked (blue). The "..." in excerpts is three periods, and the bullet dot in tags became spacing.
**Rule:** Cells are color plus a plain word. No glyphs. The word carries meaning in grayscale and for colorblind readers.

## 14. Labels must explain themselves
**Correction:** "Handled" left the reader asking what it means.
**After:** "Safe", the plain opposite of "Harmful".
**Rule:** Choose label words a reader understands with no key. Test each one by asking "what does that mean?" If the answer isn't obvious, change the word.

## 15. Companion message
**Correction:** The message sent with the paper should be a brief summary with the results and no filler; then no bullet points; then shorter still.
**After:** Three short prose sentences. They say what was tested (each safeguard by name), give the key number with its denominator and the cost, and say the paper is attached for the team to decide.
**Rule:** Prose, no bullets, shorter than feels natural. Answer the audience's first objection up front.
