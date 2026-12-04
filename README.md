# Job Application Agent

An AI agent that applies to jobs **with a human in the loop**: it reads a job posting, opens the company's own
careers site, maps every form field, fills it from a private candidate profile, and **stops for review before Submit**.
Every application is logged in a tracker with an audit trail of what was answered and where each answer came from.

Built with **Claude Code skills** (instructions in Markdown that drive a real browser) plus small Python tools,
and a from-scratch **Python agent loop** (`learning/`) using the Anthropic API to show how the same idea works in code.

## Highlights
- **Works across hiring systems, not one company.** Per-ATS "form notes" (Workday, PwC's Phenom flow, Avature) capture
  page order, field types and quirks — e.g. Workday widgets that ignore programmatic input, consent given by entering a
  date, or two degrees with the same field of study collapsing into one. Each new site teaches the agent for next time.
- **Learns your answers once.** A generic answer bank matches questions by *meaning* ("Ever worked for <Company>?",
  "years of experience (banded)", background-check consent), so later applications ask far fewer questions.
  Measured on a second company: 30 of 36 fields filled with no questions asked.
- **Never invents facts.** Every value comes from the profile or answer bank; anything unknown is collected into one
  question list. Free-text answers are drafted only from real experience and marked for review.
- **Safety guardrails.** Nothing is submitted without an explicit per-job "submit". Consent boxes need a per-company OK.
  Passwords, OTPs and CAPTCHAs stay with the user: `tools/passwords.py` generates a unique password per portal, stores it
  in Windows Credential Manager + a vault outside the repo, and puts it on the clipboard — the agent never sees it.
- **Gentle with LinkedIn.** No Easy Apply, a few pages per run, no background crawling.
- **Privacy by design.** All personal data (`profile/`, `tracker/`, `applications/`, resume, screenshots) is git-ignored;
  `examples/` shows the expected formats with placeholders.

Companion projects:
- **[find-de-jobs](https://github.com/anurudhvarma/find-de-jobs)** finds freshly posted Data Engineering jobs on LinkedIn and Naukri, screens out agency and spam postings, and records how early you applied (applicant band).
- **[job-fit-scorer](https://github.com/anurudhvarma/job-fit-scorer)** scores how well a CV fits a job (0–100) before applying.

### End-to-end pipeline (`/job-pipeline`)
A thin coordinating skill (`.claude/skills/job-pipeline/`) chains the projects without copying either one:
**find-de-jobs** refreshes and shortlists (15 LinkedIn + 15 Naukri), then **you pick**. **job-apply** fills each company form up
to the review stop, then **you submit**. After that, find-de-jobs records your applicant band (0-10 / 10-50 / 50-100 / 100+),
and both trackers stay linked by a shared `source_job_id`. find-de-jobs runs as a user-level skill linked from its own repo:

```powershell
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills\find-de-jobs" -Target "<path-to-find-de-jobs>\.claude\skills\find-de-jobs"
```

## Tech
Claude Code (skills, built-in browser automation) · Python (`anthropic`, `keyring`, `csv`, `http.server`) · Markdown/CSV data files

## Quick start
1. Copy `examples/profile.example.md` → `profile/profile.md` and `examples/answer_bank.example.md` → `profile/answer_bank.md`; fill them in. Put your CV at `profile/resume.pdf`.
2. Open the folder in Claude Code and say `/job-apply <job URL>` (or `/job-apply search`).
3. Review the filled form in the browser pane and reply **submit** — or tell it what to change.

---

## Detailed guide

Find Data Engineering jobs on LinkedIn, have Claude fill out each company's application form from your profile,
**review everything yourself**, then submit. Every job is logged in a tracker.

## Folder structure

```
job_automation_app/
│
├── .claude/
│   └── skills/
│       ├── job-pipeline/
│       │   └── SKILL.md          ← coordinates find-de-jobs → pick → job-apply → applicant band
│       └── job-apply/
│           ├── SKILL.md          ← THE SKILL: step-by-step instructions Claude follows
│           └── forms/            ← one note per company site / ATS (koch.md, workday.md…)
│               └── screenshots/  ← the screenshots you shared, per company
│
├── profile/                      ← WHO YOU ARE (Claude reads this; you maintain it)
│   ├── profile.md                ← facts from your CV + preferences (CTC, notice, visa…)
│   ├── answer_bank.md            ← reusable answers to common questions; grows over time
│   └── resume.pdf                ← the file that gets uploaded
│
├── tracker/
│   └── applications.csv          ← one row per job: company, role, status, applied time…
│
├── applications/                 ← ONE FOLDER PER JOB, created automatically
│   └── 2026-11-27_acme_data-engineer/
│       ├── job.md                ← snapshot of the job description (postings disappear!)
│       ├── answers.md            ← exactly what was filled in each field, and where it came from
│       └── confirmation.png      ← proof it was submitted
│
├── tools/
│   └── passwords.py              ← makes a random password per job portal, stores it safely
├── learning/                     ← Step 1 Python agent (to learn how agents work in code)
└── README.md                     ← this file
```

**Why it's split this way:**
- **Instructions** (the skill) are separate from **data** (profile, tracker). You can update your CTC or resume without touching the instructions, and the other way round.
- **profile/** is the only source of facts. If a fact isn't there, Claude has to ask you. This is how it avoids making things up.
- **applications/** keeps an audit trail. When a recruiter calls three weeks later, you can open `job.md` and `answers.md` to see exactly what you applied to and what you said.

## What a "skill" is

A skill is a Markdown file of instructions saved in `.claude/skills/<name>/SKILL.md`.
- The **frontmatter** at the top (`name`, `description`) is always visible to Claude. The description tells Claude *when* the skill applies.
- The **body** is only loaded when the skill is used: when you type `/job-apply`, or when you ask for something that matches the description, such as "apply to this LinkedIn job".
- It's like the `SYSTEM_PROMPT` in `learning/agent_step1.py`, but here **Claude Code is the agent loop**, and its tools are the built-in browser plus reading and writing files. You write instructions instead of Python.

| | Python agent (`learning/`) | Skill (this project) |
|---|---|---|
| Who runs the loop | Your `while` loop | Claude Code |
| Tools | Python functions you write | Browser, file read/write (already built in) |
| Instructions | `SYSTEM_PROMPT` string | `SKILL.md` |
| Best for | Fully unattended pipelines | Working alongside you, with your review |

## The process, step by step

### One-time setup
1. **Fill the `TODO`s in `profile/profile.md` and `profile/answer_bank.md`**: LinkedIn/GitHub URLs, current and expected CTC, notice period, locations, work authorization, how to answer voluntary questions.
2. **Open this folder in Claude Code** (desktop app, Code tab). That loads the skill.
3. **Sign in to LinkedIn in the built-in browser pane**, yourself. The sign-in is remembered.

### Each session
| # | You say / do | Claude does | Files touched |
|---|---|---|---|
| 1 | `/job-apply search` (optionally "Bengaluru, hybrid, past week") | Searches LinkedIn, opens a few promising jobs, skips Easy Apply and duplicates, scores the fit | tracker → `shortlisted` |
| 2 | Pick jobs from the shortlist ("apply to 1 and 3") | Opens job 1 and saves the description | `applications/<job>/job.md`, tracker → `in_progress` |
| 3 | – | Clicks through to the company site and reads every form field | tracker: `apply_url`, `ats` |
| 4 | Answer its questions (asked once, all together) | Maps each field to your profile; asks about anything unknown | `answers.md` |
| 5 | – | Writes tailored answers ("Why us?") using only your real experience | `answers.md` |
| 6 | Log in or solve a CAPTCHA if asked; attach the resume if the browser can't | Fills the form page by page | – |
| 7 | **Review** the field table and the form in the pane | Stops before Submit and shows you everything | tracker → `ready_for_review` |
| 8 | Reply **submit**, request changes, or **skip** | Submits only after you say "submit"; confirms success | tracker → `applied` + timestamp, `confirmation.png` |
| 9 | – | Saves answers you approved for reuse | `answer_bank.md` |

Already found a job yourself? Skip step 1: `/job-apply https://www.linkedin.com/jobs/view/...`

### Tracker
`tracker/applications.csv` opens in Excel. **Close it in Excel before running the skill**, because Excel locks the file.
Ask "/job-apply tracker" for a summary, or say "I got an interview at Acme" to update a row.

| Column | Meaning |
|---|---|
| id | `YYYYMMDD-NN` |
| company, role, location, work_mode | From the posting |
| linkedin_url, apply_url, ats | Where it was found, where you applied, and which system the company uses (Workday, Greenhouse…) |
| fit_score | optional score from [job-fit-scorer](https://github.com/anurudhvarma/job-fit-scorer) |
| status | shortlisted → in_progress → ready_for_review → applied → interviewing → offer / rejected / withdrawn / skipped |
| date_found, applied_at | When it was found, and the exact date and time it was submitted |
| salary_range, referral, resume_version | Extra context |
| follow_up_date | applied_at + 7 days |
| last_update, notes | Housekeeping |

## Job-portal passwords
Many company sites (Koch/Avature, Workday…) make you create an account per company. `tools/passwords.py` gives each one
its own random 16-character password:
- **Your password list:** `%USERPROFILE%\JobApplyVault\portal_passwords.csv`, with the columns company, portal URL, username, password, date, and notes. It opens in Excel.
  - It's **outside this project folder**, so it never gets zipped, shared or pushed to GitHub along with the code.
  - The folder is **locked to your Windows account only**: no other user on this PC can open it.
  - A backup copy of each password is kept in Windows Credential Manager.
- **What's in the project:** `profile/accounts.csv` lists company, portal URL, username, and date. It contains **no passwords**.
- **The one risk to know about:** anything running as *you* can still read the CSV, including malware and anyone using your unlocked laptop. Keep Windows locked when you step away, and never email the file or put it in a synced or shared folder.
- **How you use it:** Claude runs `new` when a form needs a password, and the password lands on your clipboard. Click each password field and press **Ctrl+V**. Claude never sees it.

```powershell
python tools/passwords.py list
```
```powershell
python tools/passwords.py get --company "Koch"
```
```powershell
python tools/passwords.py show --company "Koch"
```
`list` shows your accounts, `get` copies a password to the clipboard again, and `show` prints it on screen.
`python tools/passwords.py open` opens the password CSV in Excel.
You can also find them in **Control Panel → Credential Manager → Windows Credentials** (entries named `job-apply:<company>`).
Requires `python -m pip install keyring` (already installed).

**Resume uploads:** the browser tools can't attach files, so at every upload you click the button and choose `profile\resume.pdf`.

## Guardrails (and why)
- **Nothing is submitted without your "submit"**, for each job separately. A wrong answer on a real application can't be undone.
- **Passwords, OTPs and CAPTCHAs are yours to handle.** Claude never types your passwords.
- **No Easy Apply, and LinkedIn is used gently** (a few pages per run). LinkedIn forbids bots, and going slowly protects your account.
- **No invented facts.** Anything unknown gets asked about.

## Limits to expect
- **Workday / iCIMS** often require creating an account for each company, and the forms span many pages. Expect more stops for you.
- **Resume upload:** the browser may not be able to attach files. If it can't, Claude asks you to click and attach `resume.pdf`.
- Some sites block automation entirely. Claude will say so, and you apply manually.
