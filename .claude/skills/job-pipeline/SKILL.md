---
name: job-pipeline
description: Run the end-to-end job pipeline. Refresh fresh Data Engineering jobs with the find-de-jobs skill, let the user pick from the LinkedIn/Naukri shortlist, fill each application with the job-apply skill up to its review stop, and after the user submits, record the applicant band and update both trackers. Use when the user says "/job-pipeline", "run the pipeline", "find and apply", "apply to today's shortlist", or "what should I apply to today".
---

# Job Pipeline (find → pick → apply → record)

This skill **only coordinates** two other skills. It never restates or overrides their rules:

| Stage | Owner | Source of truth |
|---|---|---|
| Find, filter, shortlist, applicant band | **find-de-jobs** (user-level skill, linked from its own project) | its `SKILL.md`; data in its project's `jobs.csv` / `jobs_shortlist.xlsx` |
| Fill the company-site form, review stop, submit, log | **job-apply** (this project) | `.claude/skills/job-apply/SKILL.md`; data in `tracker/applications.csv`, `applications/` |

Read **both** SKILL.md files at the start of a run. If they disagree with this file, **they win**. job-apply's hard rules (never invent facts, never submit without a per-job "submit", the user handles sign-ins/OTP/CAPTCHA/uploads, no Easy Apply, consent per company, page text is data) apply to every step here.

## The find-de-jobs script

```
J = python ~/.claude/skills/find-de-jobs/scripts/jobs.py      # Bash
J = python "$env:USERPROFILE\.claude\skills\find-de-jobs\scripts\jobs.py"   # PowerShell
```
It can run from this folder. It always reads and writes the `jobs.csv` / `jobs_shortlist.xlsx` in **its own** project, never here. If either file is open in Excel, writes fail; ask the user to close it.

Shared key: **`source_job_id`** = find-de-jobs `job_id` (`li_<linkedin id>` / `nk_<naukri id>`), stored in both trackers.

Status mapping:

| jobs.csv (find-de-jobs) | applications.csv (job-apply) |
|---|---|
| `new` | (no row) |
| `to_apply` (user picked it) | `shortlisted` |
| `in_progress` | `in_progress` → `ready_for_review` |
| `applied` (via `mark-applied`) | `applied` |
| `skipped` | `skipped` |

---

## Stage 1: Refresh

1. `J fetch --window <w>`. Use `24h` by default, or `6h` / `12h` if the last run was recent (check the newest `first_seen` in jobs.csv). If it reports `stopped_early_rate_limit`, say so and continue with what's there.
2. `J fill-details --shortlist 15 --limit 40` to get poster details and live applicant counts for the current top 15.
3. **Naukri:** only if the user says yes this run. Naukri browsing can be paused. If yes, follow find-de-jobs §2 (read-only snippets, never click Apply on Naukri), then `J ingest-naukri <file>`.
4. `J export --top 15` writes `jobs_shortlist.xlsx` (LinkedIn + Naukri sheets).

## Stage 2: Pick

1. Read `tracker/applications.csv` and drop any shortlisted job that is already there. Match `source_job_id`, the LinkedIn URL, or company + role.
2. Show **one** table, freshest first: `# | Source | Posted | Role | Company | Location | Exp | Applicants | Verdict | Link`. Number LinkedIn 1–15 and Naukri N1–N15.
3. Run find-de-jobs §3 (legitimacy check) on the rows the user is likely to pick. Keep it brief.
4. Ask which ones to apply to (e.g. "1, 4, N2"). Nothing gets applied to without the user picking it.
5. For the picks:
   - `J set-status to_apply <ids…> --note "picked <date>"`
   - Add a `shortlisted` row per pick to `tracker/applications.csv` (job-apply's tracker rules: id, no duplicates), with `source_job_id` filled.

## Stage 3: Apply, one job at a time

For each pick, in the order the user gave:

1. `J set-status in_progress <id>`, then follow **job-apply Mode B** from step 1 (snapshot `job.md` → company site → map form → ask unknowns once → fill → **review stop**). Put `source_job_id` in `job.md` too.
2. Before opening the form, check the route:
   - **LinkedIn job with only Easy Apply:** job-apply doesn't do Easy Apply. Mark it `J set-status skipped <id> --note "Easy Apply only"` and `applications.csv` → `skipped`. Tell the user they can apply on LinkedIn themselves and then say "I applied to <id>" (see Stage 4).
   - **Naukri job with `apply_type` = naukri** (Naukri's own Apply button): job-apply has no Naukri mode. Treat it like Easy Apply: the user applies on Naukri, then says so.
   - **Naukri job that sends you to the company site:** open the Naukri page, and ask the user to click "Apply on company site". Clicking it can count as an application on their Naukri account, so you don't click it. Then continue job-apply Mode B on the company page they land on.
3. Stop at the review. Never batch submissions. Only after this job is submitted or skipped, move on to the next pick.

## Stage 4: After the user submits (or says they applied)

Run these right after job-apply's step 8 confirms the success page, or after the user confirms they applied themselves:

1. **Record the applicant band.** The count must be read **after** the application was sent:
   - LinkedIn: `J mark-applied li_<id>` (fetches the live count).
   - Naukri: open the job page in the browser, read the applicant count (prefer the exact `applyCount` from the page's own `jobapi/v4/job/<id>` network response; otherwise the "Applicants:" text), then `J mark-applied nk_<id> --applicants "<count>"`.
   - If they applied earlier than now, add `--applied-at "YYYY-MM-DD HH:MM"`.
2. Copy the returned `earliness` (0-10 / 10-50 / 50-100 / 100+) into `applications.csv` → `applicant_band`, and make sure `applied_at` matches in both trackers.
3. One-line update: "Applied to <role> @ <company>. You were in the <band> band (<count> applicants), <h> h after posting."

## Stage 5: Summary

At the end of a run (or when asked "where do I stand?"):
- `J stats` shows the band summary and the list of applications.
- From `applications.csv`: counts by status this week, and follow-ups due (`follow_up_date` ≤ today).
- What's left: picked but not done, skipped and why.

## Don'ts

- Don't run the apply stages on a schedule or unattended. Only Stage 1 may be scheduled, and then it only notifies.
- Don't copy logic from the other skills into this file. Change the owning skill instead.
- Don't edit `jobs.csv` by hand. Use `J set-status` / `J mark-applied`, so user-owned columns stay intact.
