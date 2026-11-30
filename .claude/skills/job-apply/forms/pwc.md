# Form note: PwC (all PwC firms / Acceleration Centres) — Phenom apply flow on jobs-ta.pwc.com

- **Recognize it:** job page `jobs-ta.pwc.com/global/en/job/PACPACGLOBAL<id>WDEXTERNALENGLOBAL/<slug>`;
  apply page `jobs-ta.pwc.com/global/en/apply?jobSeqNo=PACPACGLOBAL<id>WDEXTERNALENGLOBAL&step=N&stepname=...`.
  Job IDs end in `WD` (Workday back end), but the form itself is a Phenom single-page flow — not the Workday UI.
- **Steps (6):** My Information (`personalInformation`) → My Experience (`workAndEducation`) →
  Application Questions 1 of 2 (`jobSpecificQuestions`) → Application Questions 2 of 2 → Voluntary Disclosures → Review.
- **Account:** none needed up to step 3 (no sign-in or password asked). Cookie banner on job page: leave it / don't click Allow.
- **Navigation:** the bottom **Next** (`button[type=submit]`) saves the step and advances; it is NOT the final submit.
  Direct URL `.../apply?jobSeqNo=<seq>` skips the job page.
- **All fields are native `<select>` / `<input>` / `<textarea>`** → `form_input` works; labels via `label[for=id]`.
- **Tested:** 2026-11-30 on 775383WD (Data Engineer (Snowflake) - Senior Associate, Bangalore). All 6 steps mapped. Steps 1–5 filled (user + skill).

## Step 1 — My Information  (`*` = required)
| Field | Type | Value |
|---|---|---|
| Resume/CV upload | file (orange "Resume/CV" button; also Dropbox/OneDrive) | ⚠ user attaches `profile/resume.pdf`. **Do this FIRST** — the parser fills step 2 (experience, education, skills) |
| How Did You Hear About Us? * | select: Alumni / Former Intern / Job Posting Sites / Other / Brand / Website | Job Posting Sites |
| Source * | select, **appears only after "Job Posting Sites"**: iapp.org / Local CPA sites / Wall Finance / LinkedIn | LinkedIn |
| Ever worked for PwC, its brands or predecessor firms? * | select Yes/No | No |
| Country / Territory * | select | India (fill first — Region list depends on it) |
| Prefix * | select: Dr./Miss/Mr./Mrs./Ms./Professor | answer bank: prefix |
| First Name * / Middle Name / Family Name * | text | profile |
| Local Given Name(s) / Local Family Name | text | blank |
| I have a preferred name | select Yes/No | No |
| Address Line 1 * | text | answer bank: address line 1 |
| Address Line 2 * | text (**required here**) | Bangalore, India |
| City * | text | Bengaluru |
| Postal Code * | text | profile |
| Region | select (Indian states) | Karnataka (user left blank 2026-11-30 — optional) |
| Email * | text | profile |
| Phone Device Type * | select Landline/Mobile | Mobile |
| Country / Territory Phone Code * | select, labels like `India (+91)` | India (+91) |
| Phone Number * | text, **no country code** (10 digits) | profile |
| Phone Extension | text | blank |

## Step 2 — My Experience  (pre-filled from the resume parse — check, don't retype)
- **Add Experience** (repeatable, "+ Add Experience:", "Remove section ⛌"): Job Title *, Company *, Location, From * (`MM/YYYY`),
  "I currently work here" checkbox (hides To), To * (`MM/YYYY`), Role Description (textarea — parser pastes CV bullets).
  All jobs from the CV parsed correctly (titles, companies, dates) — still verify against profile.
- **Add education** (repeatable): School or University *, Degree (select, optional), Field of Study (select, long list, optional),
  From / To (Actual or Expected) (`YYYY`). Parser fills school + years but **not Degree / Field**.
  Set both from profile "Education" (PwC's lists are long and specific, e.g. "Master of Science", "Bachelor of Technology",
  "Advanced Mechanical Engineering"). Ask before setting if unsure.
- **Skills:** tag textarea "Type to add Skills" — parser fills ~30 skills from the CV. Snowflake is NOT added by the parser (not on CV) — ask whether to add.
- **Websites:** "+ Add website" (optional). **Social Network URL → LinkedIn** (text, optional): profile LinkedIn URL.

## Step 3 — Application Questions 1 of 2  (consent — ASK per application, rule 8)
| Question (exact wording, shortened) | Type | Value |
|---|---|---|
| "I agree to have my personal data processed by PwC for the purpose of recruitment for other positions than the one I have initially applied for. In the case you do not provide consent, your data will be removed…" * | select Yes/No | Yes (user, 2026-11-30) — still confirm per application |
| "I consent to receive communication, including electronic communication, from entities within the PwC network about job related events … beyond the scope of this job application." * | select No/Yes (note: **No listed first**) | No (user, 2026-11-30) |

## Step 4 — Application Questions 2 of 2  (`stepname=applicationQuestionnaire`, all required except variable pay)
Selects show only when scrolled into view in `read_page`; use `find "combobox"` to get refs for all of them.
| Question (shortened) | Type | Value |
|---|---|---|
| Legally authorized to work in the country of the position? * | select Yes/No | Yes (India roles) |
| Now or in future need PwC visa/work-authorization sponsorship? * | select Yes/No | No (India roles) |
| Related to a PwC partner, principal or employee? If yes, name + relationship * | **textarea** | No |
| How much notice must you give your current employer? * | textarea | answer bank: notice period |
| Ever applied, interviewed, received an offer, or been employed with PwC / predecessors? If yes, firm, date, location, position, name * | textarea | No on first PwC application (user, 2026-11-30); afterwards "Yes — applied online <date>, PwC AC India, <role> (<job id>), <full name>" |
| Currently or previously third-party labor / independent contractor to PwC? * | select Yes/No | No |
| Subject to a non-compete or other restriction on joining PwC? If yes, describe * | textarea | No |
| Hold the professional certifications / clearance in the job description? * | select Yes/No/Not applicable | Yes (user chose Yes 2026-11-30, JD listed none) — confirm per job |
| Current annual fixed compensation * | **number** input (digits only) | answer bank: current CTC |
| Current annual variable pay (bonus, incentives…) | textarea, optional | blank (user, 2026-11-30) |

## Step 5 — Voluntary Disclosures  (`stepname=voluntaryInformation`)
Despite the name, most fields are **required**. Values: profile.md → "Voluntary / sensitive questions" / answer bank.
| Field | Type | Value |
|---|---|---|
| Gender * | select: Female / Male / Not declared | profile: voluntary |
| Date of Birth * | text, format `YYYY-MM-DD` | profile |
| Country / Territory of Birth * | select (odd order: USA, Canada first) | India |
| Region of Birth | select, loads after country | profile: voluntary |
| City of Birth * | text | profile: voluntary |
| Marital Status * | select, India-suffixed: "Single (India)", "Don't want to Disclose (India)" … | profile: voluntary |
| Citizenship Status | select: Citizen / Naturalized / Non-citizen / Permanent Resident (India) | Citizen (India) |
| Primary Nationality * | select | India |
| Additional Nationalities | text | blank |
| Disabilities | select (India categories), optional | blank |
| Terms and Conditions: "Yes, I have read and consent to the terms and conditions" * | checkbox (Terms of Use + Privacy Statement) | ⚠ tick only after user's OK (rule 8) |

## Step 6 — Review  (`stepname=applicationReview`)
Read-only summary of every section, each with an **Edit** link back to its step, then "Attachments: resume.pdf",
then **Prev** and **Submit**. ⚠ **Submit is the final send** — never click without the user's explicit "submit".
Note: a "current" job shows `To = <current month>` on Review — display only.
Expected success text (from site config): "Successfully applied." or "Your application is processing… You will receive a confirmation e-mail…".

## After Submit
- Lands on `.../applythankyou?status=success&...` — "Thank you for your application and interest in a role with PwC." + job title/ID.
- URL carries `candidateId` (C0000…) and a Workday Candidate Home link `pwc.wd3.myworkdayjobs.com/CRM_Experienced_Careers_Site/login?...`.
- PwC asks you to **create a Workday Candidate Home account** to track progress ("progression … will be delayed" otherwise).
  Account creation needs the user's OK → `tools/passwords.py new --company "PwC" --url "https://pwc.wd3.myworkdayjobs.com/CRM_Experienced_Careers_Site"`.
- Confirmation email follows. Verified end-to-end 2026-11-30 (775383WD).

## Quirks
- **`form_input` on step 4 did not register with the page's framework** — values showed in the DOM but Next silently did nothing
  (no `applySubmit` request; console full of `classList` null errors). Fix: set value with the native setter and dispatch
  `input` + `change` + `blur` events (or type/click like a person), then click Next. Check the URL moved to the next `step=`.
- Each Next sends `POST /applySubmit` with `"stepNum <name> submitted successfully"` — that's a step save, not the final application.
- Two "Next" buttons in the DOM: the carousel's `slick-next` (type=button) and the form's `btn-next` (type=submit) — use the submit one.
- Conditional fields appear after a choice (Source after "Job Posting Sites") — re-read the page after each select.
- Experience/education entries come from the resume parse; re-uploading the resume may re-parse and overwrite edits.
- Many similar PwC AC India roles share this exact flow (e.g. 767629WD, 775386WD) — reuse this note.
