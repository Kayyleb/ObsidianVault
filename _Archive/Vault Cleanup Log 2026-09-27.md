---
tags:
  - archive
---
# Vault Cleanup Log (2026-09-27)

Full backup from before the cleanup: `Obsidian Vault/Vault-backup-2026-09-27.zip` (outside the vault).

None of your written content was changed. Every edit falls into one of these:
- **Frontmatter** (tags, plus the old file name as an alias so search still finds it)
- A **Related** section at the bottom of each note (hub, previous/next, see also)
- **Links updated** to point at renamed files

## Tag system

| Tag | Used for |
| --- | --- |
| `school/math/discrete`, `school/math/linear-algebra`, `school/math/stats` | Math course notes |
| `school/linux`, `school/senior-project` | Other school notes |
| `code/workout-tracker`, `code/web-pool` (Punch keeps its own `punch` tags) | Project docs |
| `project` + `status` | Project home notes, which feed the Dashboard's "Active projects" table |
| `reference/docker`, `reference/api` | Reference guides |
| `hub` | Hub notes in `Tags/` |
| `stub` | Unfinished notes (Graph Theory, Stats 14.1) |
| `goals`, `area/*`, `daily`, `career` | Dashboard starter notes |

Hub notes still work the same way. Each one now also lists its notes in order.

## Renamed

| Old | New |
| --- | --- |
| Linear 1.1 -- 1.4 | Linear Algebra 1.1-1.4 - Systems of Linear Equations |
| linear transformations -- 1.9 | Linear Algebra 1.9 - Linear Transformations |
| linear 1.10 & 2.1 | Linear Algebra 1.10 & 2.1 - Applications and Matrix Operations |
| linear 2.2 | Linear Algebra 2.2 - Inverse of a Matrix |
| Linear_Algebra_2.9_Study_Notes | Linear Algebra 2.9 - Dimension and Rank |
| Linear_Algebra_3.1_Study_Notes | Linear Algebra 3.1 - Intro to Determinants |
| Linear_Algebra_3.2_Study_Notes | Linear Algebra 3.2 - Properties of Determinants |
| Stats II 10.1 | Stats 10.1 - Hypothesis Testing and Errors |
| Stats II 10.2 | Stats 10.2 - P-Value Approach |
| Stats Calculating P-Value | Stats - Calculating P-Values |
| Stats 11.1 | Stats 11.1 - Two Proportions, Independent Samples |
| Stats 11.2 | Stats 11.2 - Two Means, Dependent Samples |
| Stats 12.1 | Stats 12.1 - Goodness-of-Fit Test |
| Stats 12.2 | Stats 12.2 - Chi-Square Independence and Homogeneity |
| Stats 12.3 | Stats 12.3 - Chi-Square Tests Summary |
| number_theory_notes | Discrete Math - Number Theory |
| 01_Shell_and_Linux … 04_Files_Pipes_and_Networking | Linux 01 - Shell and Bash Scripting … Linux 04 - Files, Pipes and Networking |
| Workout Tracker README, 01-architecture … 08-gotchas-and-maintenance | Workout Tracker 00 - README … Workout Tracker 08 - Gotchas and Maintenance |
| Senior Proj_/plaid-api-reference | Senior Project/Plaid API Reference |
| Jobs | Job Applications |
| Images/header-bg.jpg.jpg | Images/header-bg.jpg (the Dashboard CSS expects this name, so the header image was broken) |

## Moved to this archive

- `Stats 12.1 (# Name Clash …)`: a Proton Drive duplicate. It only contained `[[Mathematical Stats]]`, which the real note already has, so there was nothing to merge.
- `Pasted image 20260719202602.png.md`: an empty stray file.
- `Images/Pasted image 20260719202452.png` and `…202457.png`: exact copies of `Pasted image 20260719201949.png`, which is kept.
- `Images/Screenshot 2026-07-12 at 5.07.13 AM.png`: not used in any note.
- `Obsidian settings conflicts/`: 7 Proton Drive "Edit conflict" copies of settings files. All were older than the current settings.

## Other edits

- **Phantom links fixed:** matrix examples like `[[−1, 0], [0, −1]]` in Linear Algebra 1.9 and 1.10 & 2.1 were being read as links. They're now inline code. The text is the same.
- **New hubs:** [[Personal Code Projects]] (was linked but didn't exist) and [[Career]]. [[School]] was empty and now lists its hubs.
- **Dashboard:** added a 🗺️ Hubs card. Also created the notes it linked to that didn't exist: [[Daily Notes]], [[2026 Goals]], [[Q4 Focus]], [[Monthly Review]] (was empty), [[Health Log]], [[Finance Overview]], [[Reading List]].
- **Punch Home:** added `project` tag, status, next action, and a Related section. The Punch file names were left as they were.
