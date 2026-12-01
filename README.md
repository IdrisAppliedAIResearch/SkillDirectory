# SkillDirectory

A directory of agent skills for [Claude Code](https://claude.com/claude-code). Each folder under `skills/` is one self-contained skill: a `SKILL.md` with its instructions, plus the scripts, references and assets it uses. Claude loads a skill when a request matches its description, so you don't have to name it.

## Skills

| Skill | What it does |
|---|---|
| [motion-deck](skills/motion-deck) | Builds an animated slide deck as one HTML page: a white 16:9 stage in a navy-and-blue palette, very few words, and a GSAP timeline per slide where dots, counters and bars act out the point. |
| [white-paper](skills/white-paper) | Writes and renders a short, print-ready white paper as a PDF: a title page, one findings page and an optional color-coded visual page. Objective, third person, every number traceable to data. |

## Install

Clone the repo and copy the skills you want into your personal skills folder:

```sh
git clone https://github.com/IdrisAppliedAIResearch/SkillDirectory.git
cp -R SkillDirectory/skills/motion-deck SkillDirectory/skills/white-paper ~/.claude/skills/
```

To share a skill with everyone working in a project, copy it into that project's `.claude/skills/` folder instead.

## Requirements

The skills are plain instructions, so they install with nothing else. Some steps call helper scripts that need these tools:

| Skill | Script | Needs |
|---|---|---|
| motion-deck | `scripts/snap.mjs` (still frames and PDF export) | Node.js, Playwright, and Chromium or Google Chrome |
| white-paper | `scripts/render.py` (renders the PDF and page images) | Python 3, Google Chrome (or set `CHROME` to its path), `pip install pymupdf` |
| white-paper | `scripts/compare_pages.py` (diffs two versions page by page) | Python 3, `pymupdf` |

Decks built with motion-deck load GSAP from cdnjs and their fonts from Google Fonts, so they need a network connection when they open.

## Layout of a skill

```
skills/<name>/
  SKILL.md        name, description and instructions (required)
  assets/         templates the skill copies and fills in
  references/     longer guidance it reads only when needed
  scripts/        helpers it runs
```

## Adding a skill

1. Create `skills/<name>/` with a `SKILL.md` whose frontmatter has a `name` that matches the folder and a `description` that says what the skill does and when to use it.
2. Keep it general: no client names, internal systems, credentials, personal data or real project figures in the instructions, examples or assets.
3. Add a row for it to the table above.
