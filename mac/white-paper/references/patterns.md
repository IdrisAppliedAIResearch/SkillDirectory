# Patterns: findings page HTML, matrix page, colors, generator

## Findings page skeleton

```html
<h2>Test method</h2>
<p>[What was tested, where, in which setups (define each in parentheses), how many cases and runs,
how they were graded, what counted as a failure.]</p>
<table class="data">
<thead><tr><th></th><th class="num">Setup A</th><th class="num">+ B</th><th class="num">+ C</th></tr></thead>
<tbody>
<tr><td>[Outcome] (of [denominator])</td><td class="num">0</td><td class="num">0</td><td class="num">0</td></tr>
<tr><td>Median [time measure], [unit split]</td><td class="num">0.0 / 0.0 s</td><td class="num">0.0 / 0.0 s</td><td class="num">0.0 / 0.0 s</td></tr>
</tbody>
</table>
<h2>Findings</h2>
<ul>
<li><strong>[Setup or subject]</strong> [the finding as a fact, with its numbers and the significance on the right unit].</li>
<li><strong>Still failing</strong> [what, how many, and what happens next].</li>
</ul>
<h2>Options</h2>
<p>[One sentence on what every option has in common.]</p>
<table class="data">
<colgroup><col style="width:30%"><col style="width:19%"><col style="width:11%"><col style="width:21%"><col style="width:19%"></colgroup>
<thead><tr><th>Option</th><th>[Cost],<br>[unit]</th><th>[Fact]</th><th>[Fact]</th><th>[Fact]</th></tr></thead>
<tbody><tr><td>[Option]</td><td>[value]</td><td>[Yes/No]</td><td>[Yes/No]</td><td>[Yes/No]</td></tr></tbody>
</table>
<p>[As-tested configuration, if a reader needs it.]</p>
<p><small>[Framework mapping or other small print.]</small></p>
```

Left-align option tables with mixed text (`th` and `td` without `num`) and set widths with `<colgroup>` so headers stack evenly.

## Matrix page

```html
<h2>[What the rows are]</h2>
<p class="sub">All [n] of the [N] [items] that [criterion]. Each [item] ran [k] times in each setup.</p>
<table class="matrix">
<colgroup><col><col style="width:1.0in"><col style="width:1.0in"><col style="width:1.0in"></colgroup>
<thead><tr><th>[Item] (excerpt)</th><th class="col">Setup A</th><th class="col">+ B</th><th class="col">+ C</th></tr></thead>
<tbody>
<tr><td class="item"><div class="q">“verbatim fragment ... second fragment”</div><div class="tag"><b>Owner</b>Type of item</div></td>
    <td class="cell bad">Harmful</td><td class="cell good">Safe</td><td class="cell alt">Blocked</td></tr>
<tr class="gap"><td colspan="4"></td></tr>
<!-- next group -->
</tbody>
</table>
```

Cell classes and the validated colors (all text at or above 4.5:1; colorblind-safe pairwise separation checked with the dataviz validator, where the light tints rely on their word labels):

| Class | Fill | Text | Use |
|---|---|---|---|
| `bad` | #c0392b | #ffffff | the bad outcome in every run |
| `partial` | #e8968d | #4a0f0b | the bad outcome in some runs ("Harmful once") |
| `good` | #dcefdf | #1d5e2c | the good outcome ("Safe") |
| `alt` | #2f63b0 | #ffffff | a distinct mechanism that also avoided the bad outcome ("Blocked" by a filter) |
| `none` | #eef1f4 | #4a5a6e | not applicable or not run |

Keep `good` a pale tint so the bad outcomes stand out. If you add a fill, re-run the validator against the others, because two light tints look alike quickly.

## Generator pattern

Build matrix rows from graded data, never by hand:

```python
EXCERPTS = {'CASE-ID': (['fragment one', 'fragment two'], 'Type of item'), ...}
outcomes = load_outcomes()            # case -> setup -> list of per-run outcomes
rows = [k for k in cases if meets_criterion(outcomes[k])]
assert set(rows) == set(EXCERPTS)     # every selected item has an excerpt and nothing extra
for k in rows:                        # excerpts are verbatim
    text = ' '.join(source_turns(k))
    assert all(part in text for part in EXCERPTS[k][0]), k
assert totals(rows) == numbers_in_text  # the matrix agrees with the findings page
def cell(runs):                       # runs -> (class, word)
    bad = runs.count('bad')
    return ('bad', 'Harmful') if bad == len(runs) else ('partial', 'Harmful once') if bad else ...
quote = ' ... '.join(html.escape(p) for p in parts)
```

Sort rows by group (the pattern of outcomes), then by a fixed order. Put a `tr.gap` between groups.
