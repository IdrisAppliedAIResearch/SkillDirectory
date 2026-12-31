# SkillDirectory

A directory of agent skills for [Claude Code](https://claude.com/claude-code) and other agents that read `SKILL.md`, such as DeepSeek Harness and OpenCode. The folders [`mac`](mac) and [`windows`](windows) hold the same skills, each with scripts that run on that system. Every folder in them is one self-contained skill: a `SKILL.md` with its instructions, plus the scripts, references and assets it uses. Claude loads a skill when a request matches its description, so you don't have to name it.

## Skills

| Skill | What it does |
|---|---|
| motion-deck ([Mac](mac/motion-deck), [Windows](windows/motion-deck)) | Builds an animated slide deck as one HTML page: a white 16:9 stage in a navy-and-blue palette, very few words, and a GSAP timeline per slide where dots, counters and bars act out the point. |
| white-paper ([Mac](mac/white-paper), [Windows](windows/white-paper)) | Writes and renders a short, print-ready white paper as a PDF: a title page, one findings page and an optional color-coded visual page. Objective, third person, every number traceable to data. |

## Install

Clone the repo and copy the skills you want into your personal skills folder. On a Mac:

```sh
git clone https://github.com/IdrisAppliedAIResearch/SkillDirectory.git
cp -R SkillDirectory/mac/motion-deck SkillDirectory/mac/white-paper ~/.claude/skills/
```

On Windows, in PowerShell:

```powershell
git clone https://github.com/IdrisAppliedAIResearch/SkillDirectory.git
Copy-Item -Recurse -Force SkillDirectory\windows\motion-deck, SkillDirectory\windows\white-paper $HOME\.claude\skills\
```

DeepSeek Harness reads skills from `~/.dsh/skills`, OpenCode from `~/.config/opencode/skills`.

To share a skill with everyone working in a project, copy it into that project's `.claude/skills/` folder instead.

## Requirements

The skills are plain instructions, so they install with nothing else. Some steps call helper scripts that need these tools:

| Skill | Script | Needs |
|---|---|---|
| motion-deck | `scripts/snap.mjs` (still frames and PDF export) | Node.js, Playwright (`npm i -g playwright-core` is enough next to Google Chrome), and Chromium or Google Chrome |
| white-paper | `scripts/render.py` (renders the PDF and page images) | Python 3, Google Chrome (or set `CHROME` to its path), `pip install pymupdf` |
| white-paper | `scripts/compare_pages.py` (diffs two versions page by page) | Python 3, `pymupdf` |

Decks built with motion-deck load GSAP from cdnjs and their fonts from Google Fonts, so they need a network connection when they open.

## Layout of a skill

```
mac/<name>/  and  windows/<name>/
  SKILL.md        name, description and instructions (required)
  assets/         templates the skill copies and fills in
  references/     longer guidance it reads only when needed
  scripts/        helpers it runs
```

## Adding a skill

1. Create `mac/<name>/` with a `SKILL.md` whose frontmatter has a `name` that matches the folder and a `description` that says what the skill does and when to use it.
2. Keep it general: no client names, internal systems, credentials, personal data or real project figures in the instructions, examples or assets.
3. Copy it to `windows/<name>/`. Change there only what Windows needs, and name each changed file with its reason in `check.py`. The same goes for later changes: make them in both folders.
4. Run `python check.py`. GitHub does the same after each push, and tries the scripts of both folders on a Mac and on Windows.
5. Add a row for it to the table above.
