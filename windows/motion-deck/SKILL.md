---
name: motion-deck
description: "Build an animated slide deck as one HTML artifact in one house style, in a navy-and-blue palette by default: a white 16:9 stage with navy type and one blue signal accent, Archivo and IBM Plex Mono, very few words, and every slide a GSAP timeline where dots, counters, needles and bars act out the point. Use this whenever the user wants a deck, slides, a presentation, a pitch, a readout, a demo walkthrough, or results shown to an audience slide by slide, or says 'animated slides' or 'motion deck', even if they never say 'animated' or 'HTML'. Skip it only when the user names another format (.pptx, Google Slides, the Slides artifact type)."
metadata:
  author: IdrisAppliedAIResearch
---

# Motion Deck

A motion deck is a horizontal run of 16:9 slides on one HTML page, styled like a keynote with magic moves. Each slide acts its point out in motion rather than spelling it in text. Words are labels; numbers and moving dots carry the argument.

The look and the engine are one house style; the colors are a navy-and-blue palette. `assets/template.html` is that engine with five example slides. Copy it and write new scenes. Don't restyle it: reproduce this look.

## Workflow

1. **Get the story and the facts.** Find out who the audience is, what they should believe at the end, and which figures prove it. Every number and claim on screen comes from the user's sources. Gather them in a short fact sheet (each claim, its source, its date) with a do-not-claim list: what is planned, untested or unknown. Build only from it. Ask for missing figures rather than inventing them, because people act on what a deck shows.
2. **Outline before code.** For each slide, write the chrome title, the one hero element (a number, a field of dots, a comparison), and what the motion does. Keep one idea per slide, usually 6-14 slides, with a poster title first and usually a one-line closer last. If the story isn't settled yet, show the outline and get a yes.
3. **Build from the template.** Copy `assets/template.html` to the working file (the scratchpad unless the user names a place). Replace `D` with the real data, delete the example scenes you don't need, and write new ones. Leave the engine, CSS and helpers as they are. When a slide needs a mechanism beyond the template's, take it from `references/patterns.md`.
4. **Check, review, then publish** (see the last sections).

## The look

Palette. The tokens live in the CSS and are mirrored as JS constants, because canvas and SVG need literals.

| Name | Hex | Role |
|---|---|---|
| BED | #FFFFFF | page and stage |
| LINE / LINE2 | #D9D9D9 / #A6A6A6 | rules, bin walls, empty bar tracks, things that went quiet |
| CHALK | #00395E | primary text and numbers (navy) |
| FOG | #5A5A5A | secondary labels, units, the incumbent, baseline or "today" |
| SIGNAL | #0071BC | the one thing to remember: the new way, our result, the answer (blue) |
| STEEL | #8D8D8D | neutral data dots |
| CAT | #80B8DE #0071BC #00395E | three ordered categories (low · mid · high) |
| NAVY · WHITE · SKY | #00395E #FFFFFF #4D9CD0 | inverse slides: the poster title and the closer sit on navy (`stage.section.classList.add('inverse')`) with white type and sky accents |
| TINT | #E6F1F8 | a lit card's fill, under a SIGNAL outline |

Signal stays rare so that it always means "this one". When a second actor needs its own identity, use PEOPLE green #12890E (people and staff, a hand-off to a person) or STOP red #E31C3D (once, for a stop or a block). Use the colors only: no logos, seals or organization names unless the user asks for them. If the user names another brand, swap the CSS tokens and the JS constants together.

Type:
- `.lbl` is Archivo 600, uppercase, tracked 0.14em. Use it for titles and labels. Archivo's & reads as an 8 at this tracking, so wrap any Archivo text that contains & in `amp()`.
- `.num` is Archivo condensed (wdth 85, wght 600) with tabular figures. Every number uses it.
- `.mono` is IBM Plex Mono. Use it for sub-labels, axis ticks, units, code, spoken lines, and rate labels like `× 40 SPEED`.
- Sizes are in design units: poster title 100, hero numeral 200 (160 at four or more digits), closer 64, lane results 44-84, row values 40, chrome title 22, labels 16-20. Nothing goes under 16, and `txt()` clamps to that. For fitting, `.lbl` runs about 0.73 × size per character and `.mono` 0.62 × size.

Stage. Every slide is a 1600 × 900 design-unit stage with three layers: canvas for particles, SVG for rules, bars and shapes, and HTML for text. Place everything by coordinates. The stage letterboxes to any screen, and under 700px wide the slides stack vertically.

Chrome. The chrome title sits top-left at (80, 100) and a two-digit slide number top-right. The poster title and the closer have no chrome.

Layouts:
- **Visual + numerals.** The visual fills the left zone (x 80-1000). The numeral zone sits at right (x 1080-1520): hero at y 150, its label at 372, an optional 0-100 strip with a needle at 448, and value rows from 540 every 56.
- **Two lanes.** The same visual runs twice side by side (zones at x 180 and x 860, w 560) for a race or a before/after.
- **Profile rows.** Full-width metric rows, each holding two lanes of bars (x 480 and x 1060, w 460).
- **Center.** Only the poster title and the closer.

The poster title's background is one quiet ambient loop that is about the deck's subject: rings from points for calls or outreach, a network for systems, a waveform for audio, a dot field for data, packets along lanes for a process. The template's dot field is one example, not a default to reuse (patterns §13).

## Words

Low word count is the style. A slide carries one chrome title, short labels and numbers. Only the closer is a sentence.
- Chrome title: an uppercase noun phrase of six words or fewer, with context joined by ` · `. Examples: `BLIND · 43 ITEMS · HELD OUT FROM TRAINING`, `PER ITEM`, `FASTER, CHEAPER, SMARTER`.
- Labels run 1-4 words. Mono sub-labels can stretch to about 7, like `EACH WORD SEES ONLY WHAT CAME BEFORE`.
- Use words the room recognizes. For a non-technical audience, `ADJUSTABLE DIALS INSIDE` beats `PARAMETERS`.
- Units go in the small mono unit slot (`ms`, `%`, `s`), never inside the number.
- The poster title is two short lines. The closer is one sentence in sentence case, revealed word by word at speaking pace.

If a slide needs a paragraph to make sense, the visual isn't doing its job. Redesign the motion instead of adding words.

For clients and stakeholders, every word has to survive a skeptic in the room:
- Cut what invites a question you can't answer. That means promises (`THE NEW WAY`, `NOT YET`, a sign-off nobody owns), absolutes (`NOTHING ELSE`, `DONE`), figures the picture doesn't need, and credit given to the wrong part (say what each part actually does).
- Show documented figures only. A projected impact (savings, shorter waits, staff freed) reads as a commitment however it is labeled, so leave it out unless the user insists, and then keep its basis on screen.
- A slide with figures gets a small source line: mono 16 fog at (80, 772), `SOURCE · <report or page title>`.
- Real words beat paraphrase. Quote a system's actual lines, and mark an example as an example (`EXAMPLE CALL`).

## Motion

Each slide is one GSAP timeline. It plays when the slide becomes active and resets after the slide fully leaves, so a revisit replays it. Motion is the argument:
- **Find the picture.** Ask what the audience would see if the claim were a physical process. Items become one dot each. A process becomes gates the dots walk down. Two systems become two lanes doing the same job. A change shows the same elements moving from the before arrangement to the after. A metric becomes a hero numeral counting up with a needle on the strip. Let the entrance itself prove the point: on a slide about how a BERT model reads, the chatbot side arrives one word at a time while the BERT side arrives all at once.
- **One picture across slides.** When consecutive slides are one process changing, each opens on the last one's end frame, pixel for pixel, and changes it (patterns §14).
- **One dot is one real item.** Counts step when an item lands, never ahead of what's on screen. A score appears only after every item behind it has landed.
- **Right is solid, wrong is hollow,** and every landing pulses a halo. A hollow numeral or needle marks a figure that isn't the real test yet.
- **Use real time when it fits, and say so when it doesn't.** Run at the measured rate. When the timeline has to compress, swap the rate label (`REAL TIME` becomes `× 60 SPEED`) and keep the clock in true units. `PACE` slows every timeline, so set it to 1 in any deck that claims real time.
- **Numbers count up**, from 0 or from their previous value, with `power2.out`. Changing text fades out (0.15s), swaps, then fades back in (0.2s).
- **Rhythm:** fades take 0.3s; moves and counters take 0.6-0.9s; stagger items 0.004-0.02s apart and groups or rows 0.12-0.16s apart. A slide's main action finishes within about 3-6s. The template runs at `PACE = 0.8`. When a slide has two beats the presenter will talk between, pause it on a build (patterns §15).
- **Ambient loops** (title pings, a process that keeps running) go in `stage.loops` so that reset kills them.
- **Reduced motion:** the engine jumps each timeline to its end, and loops show a still frame.

## Writing a scene

```js
// NN NAME · what this slide argues. Data: where each figure came from (file, query, date).
scenes.push((stage) => {
  stage.chrome('TITLE · CONTEXT');
  // build: put every element at its resting place, then hide whatever animates in
  const z = numeralZone(stage, { heroText: '0', heroLabel: 'WHAT THE HERO COUNTS', strip: false });
  hideAll(z.heroLabel);
  return () => {
    const tl = gsap.timeline({ paused: true });
    tl.add(counter(z.hero.n, 0, D.total, fmt.int, 0.9), 0.3);
    tl.add(fade(z.heroLabel), 1.1);
    return tl;
  };
});
```

The engine makes one slide per entry in `scenes`, in order. Reset restores HUD text and opacity from a snapshot taken after the build, particles from `home()`, and tweened properties through `tl.revert()`. Anything else a timeline changes needs a restore function in `stage.resets`. Inside a timeline, give `fromTo` `immediateRender: false` so the build frame doesn't flash. Patterns §18 lists the traps that break a clean reset or layout.

`references/patterns.md` holds code for the rest of the vocabulary:
- the sorting machine (hopper, gates, bins, miss tray)
- racing lanes with honest clocks
- a pipeline collapsing to one pass
- fields of thousands of dots
- word chips with attention arcs
- a wall of text that organizes into a record
- learning curves
- a systems × items matrix
- build, cross out, and become something else
- title backgrounds
- one picture across slides
- builds that wait for the presenter's click
- a recorded call with live captions

Read it when a slide calls for one of these.

## Media

Audio or video plays from a supporting file published next to the page (`files` on the Artifact publish). Artifacts serve .mp3, .wav, .ogg, .mp4 and .webm but not .m4a, so convert first (`ffmpeg -i in.m4a -ac 1 -b:a 48k out.mp3`). A recording carries whatever was said in it. Names, birth dates and numbers go out to everyone the deck reaches, so confirm with the user before publishing one.

## Before publishing

- Every figure on screen traces to `D` and to a source comment, and nothing on the do-not-claim list appears.
- No slide has a paragraph, and every chrome title is six words or fewer plus context.
- The script parses: `node -e "new Function(require('fs').readFileSync('deck.html', 'utf8').match(/<script>\r?\n([^]*?)\r?\n<\/script>/)[1])"` prints nothing. An error in it also shows up in the `errors` that `snap.mjs` reports.
- Look at every slide. `node scripts/snap.mjs deck.html <outdir>` writes each slide's end frame. If a sandbox keeps the browser from starting, ask to run this one command outside it, rather than skip the look. Fix overlaps, clipping and cramped or misaligned labels, and look at a few mid-motion frames too.
- A revisit replays cleanly (leave the slide, come back, and the first frame matches), and slides that continue one picture hand off pixel for pixel (patterns §14, §17).
- For a client or stakeholder deck, run a wording review before it goes out: three independent reads, one for accuracy against the sources, one as a skeptical client, and one for what could be cut. Apply what holds up.
- Without an Artifact tool (as in DeepSeek Harness or OpenCode), the finished HTML file is the deck: save it where the user can find it and hand it over as a file. With one, publish with it. The deck is a custom page, so run the quickstart with intent `other`, not `slides`: the Slides type can't run these timelines. Make the `<title>` the deck's name in two to four words (like "The Long Wait"), pass icon `slides` on the first publish, and write a one-sentence description.
- This look (the navy-and-blue palette, light in both themes, navy inverse slides) and the amount of motion are the house style. Keep them even where general artifact guidance would steer elsewhere.
- Republishing updates the deck for everyone it's shared with, so show the user a big change before you republish a shared deck.
- In the reply, tell the user how to drive the deck: arrow keys, space or Page Down to advance, Home and End to jump.

## Share as PDF

When the user wants a document version to send around, run `node scripts/snap.mjs deck.html <outdir> --pdf deck.pdf`. It writes one 16:9 page per slide, each slide's end frame at 2x, with the progress bar hidden. A slide that only makes sense moving or playing can pose itself for the capture with `stage.still = () => {...}`, such as an audio slide seeked to its outcome. The pages are images, so the text isn't selectable. Put the PDF where the user can find it (not the scratchpad) and give them the path.
