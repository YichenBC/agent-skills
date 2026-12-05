# agent-skills

Personal hub for **self-authored agent skills** (single source of truth) and a curated **registry of favorite third-party skills** with upstream GitHub paths and one-line install commands.

Compatible with Antigravity, Claude Code, Codex CLI, Cursor, and [`npx skills`](https://github.com/vercel-labs/skills).

---

## 1. Self-Authored Skills (`skills/`)

Install all self-authored skills directly via:

```bash
npx skills add YichenBC/agent-skills
```

Or clone locally as your single source of truth and symlink into `~/.gemini/config/skills`:

```bash
git clone git@github.com:YichenBC/agent-skills.git ~/Documents/agent-skills
~/Documents/agent-skills/scripts/install.sh
```

| Skill | Summary | Entry |
|---|---|---|
| **`research-engineering-taste`** | First-principles research & engineering taste distilled around Musk's Raptor 1->3 simplification philosophy, 15°–30° topic offset, pruning rules, `1 -> 3 -> iterate` debugging, ceiling-anchored benchmarks, and paper vs. tech-report storytelling. | [SKILL.md](skills/research-engineering-taste/SKILL.md) |
| **`autonomous-gpu-rd`** | Zero-silent-gap protocol for orchestrating multi-hour SSH GPU training, DDP preflight checks, exit watchers, cron watchdogs, and parallel multi-track R&D. | [SKILL.md](skills/autonomous-gpu-rd/SKILL.md) |
| **`autoresearch-decision-flow`** | Low-token single-source-of-truth decision tree/dataflow DAG (`summary` ASCII tree recall), conditional-rejection registry (`exact_setting` + `reopen_if`), external prior provenance log, regression anchor tracker, and interactive SVG HTML dashboard for multi-iteration Auto-Research campaigns. | [SKILL.md](skills/autoresearch-decision-flow/SKILL.md) |
| **`hundred-agent-panel`** | Evidence-grounded 100-agent adversarial product discovery, Go/No-Go validation, and multi-round stateful roundtable deliberation with anti-bias controls and a 5-pillar expert constitution. | [SKILL.md](skills/hundred-agent-panel/SKILL.md) |

---

## 2. Favorite External Skills (`external-skills.json`)

Machine-readable index lives in [`external-skills.json`](external-skills.json). Install everything in one command via `./scripts/install.sh --with-external`, or pick individually:

| Skill / Suite | Upstream Repo & Path | Category | Install Command |
|---|---|---|---|
| **design-taste-frontend** (`taste-skill`) | [`Leonxlnx/taste-skill`](https://github.com/Leonxlnx/taste-skill/blob/main/skills/taste-skill/SKILL.md) (`skills/taste-skill/SKILL.md`) | Frontend & Design | `npx skills add Leonxlnx/taste-skill` |
| **frontend-design** | [`anthropics/skills`](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) (`skills/frontend-design/SKILL.md`) | Frontend & Design | `npx skills add anthropics/skills --skill frontend-design` |
| **web-design-guidelines** | [`vercel-labs/agent-skills`](https://github.com/vercel-labs/agent-skills/blob/main/skills/web-design-guidelines/SKILL.md) (`skills/web-design-guidelines/SKILL.md`) | Frontend & Design | `npx skills add vercel-labs/agent-skills --skill web-design-guidelines` |
| **find-skills** | [`vercel-labs/skills`](https://github.com/vercel-labs/skills/blob/main/skills/find-skills/SKILL.md) (`skills/find-skills/SKILL.md`) | Meta / Discovery | `npx skills add vercel-labs/skills --skill find-skills` |
| **Expo & EAS Suite (26 skills)** | [`expo/skills`](https://github.com/expo/skills/tree/main/plugins/expo/skills) (`plugins/expo/skills/`) | Mobile (Expo / RN) | `npx skills add expo/skills` |
| **Google Workspace CLI (16 skills)** | [`googleworkspace/cli`](https://github.com/googleworkspace/cli/tree/main/skills) (`skills/`) | Productivity | `npx skills add googleworkspace/cli` |

---

## Workflow (Single Source of Truth)

- Local `~/.gemini/config/skills/<skill>` symlinks directly to `~/Documents/agent-skills/skills/<skill>`.
- Edit any skill once in place -> immediately live in your agent -> `git add -A && git commit && git push` to sync to GitHub.
- To bookmark a new favorite third-party skill, add one entry to [`external-skills.json`](external-skills.json) and the table above.
