# Form note: Koch (Koch Industries & affiliates) — Avature ATS

- **Recognize it:** URL `koch.avature.net/.../careers/YourInformation?jobId=NNNNNN`; KOCH logo top-left;
  progress bar **Your Information → Questions → Sign & Submit** (3 steps). Affiliates (e.g. Molex) use it too.
- **ATS:** Avature. Other companies on Avature (`*.avature.net`) likely share the widget behaviour below.
- **Account:** page 1 **creates an account** — "Create a password for your account" (Password + Confirmation,
  ≥10 chars, upper+lower+number, no personal info). → The USER types the password. Ask before account creation.
- **Screenshots:** `screenshots/koch/01…06`.
- **Tested:** 2026-11-27 on job 197916 (Data Engineer, Molex, Bangalore). Page 1 filled except items marked ⚠.

## Page 1 — Your Information  (`*` = required)

### Create a password for your account
| Field | Value |
|---|---|
| Password * / Password Confirmation * | ⚠ user types it |

### Your information
| Field | Type | Value |
|---|---|---|
| Given Name (First) * | text | profile: first name |
| Middle Name | text | blank |
| Family Name (Last) * | text | profile: last name |
| Preferred First Name | text | blank |
| Jurisdiction/Country * | native select | India |
| Street Address * | text | profile: street address |
| City * | text | Bangalore |
| State/Province * | native select — shows "Not required" until Country is set, then loads states | Karnataka |
| Postal Code * | text | profile: postal code |

### Contact Information
| Field | Type | Value |
|---|---|---|
| Primary Email * | email | profile |
| Phone Number * | tel (placeholder `+1555-555-5555`) | profile phone with country code, no spaces (`+91XXXXXXXXXX`) |
| SMS messages? * | radio | No |
| Emails about opportunities/news? * | radio | No |

### Preferences
| Field | Type | Value |
|---|---|---|
| Willing to relocate? | radio | Yes |
| Salary Requirements (numerals only) | text | profile: expected CTC, digits only |
| Currency | **searchable AJAX dropdown** | Indian Rupee - INR |
| Hourly / Monthly / Annually | radio | Annually |

### Attachments
| Field | Value |
|---|---|
| Resume (file) | ⚠ user attaches `profile/resume.pdf` |
| "User", "File Uploaded", "Skills" selects | hidden internal fields — ignore |

### Employment History (repeatable; "ADD ANOTHER")
Per entry: Position Title *, Company *, Start Date * (month input, value `YYYY-MM`), Current? * (radio),
End Date * (month input, appears only when Current = No). Enter all 4 jobs newest-first:
| Title | Company | Start | Current | End |
|---|---|---|---|---|
| (each job from profile "Work experience", newest first) | company name as in profile | `YYYY-MM` | Yes for current job only | `YYYY-MM` |

### Education (repeatable)
Per entry — more fields than the first screenshot showed:
Education (Degree, Certification, Training) * (AJAX dropdown) · In Progress * (radio) ·
Institution/Program * (AJAX dropdown; "Other / Not Listed" if missing → then Institution Name * text) ·
Specialization/Major * (AJAX dropdown; then Specialization/Major Name * if Other) ·
Graduation Date (Completed or Anticipated) *.
| Degree | Institution | Major | Graduated | In progress |
|---|---|---|---|---|
| (each degree from profile "Education") | institution (searchable) | closest Major option — exact name may not exist | – | No |
- Degree options: Some High School or Less · High School/GED · Technical Diploma · Certification or Training ·
  Associate's Degree/College Diploma · Bachelor's Degree · Master's Degree · Doctorate.
- Institution and Major are searchable: type a distinctive word of the institution / major and pick the exact option.
- **Graduation Date only appears when In Progress = Yes** — completed degrees don't need it.

### Preferred Language for Communications
Searchable select, defaults to English — leave it.

### Privacy Acknowledgement
`I Agree *` checkbox (+ auto "Date accepted"). A second "China Privacy Acknowledgement" box exists but is
hidden for India. ⚠ Ask the user before ticking. Text: "Continue" also adds you to Koch's talent community.

### Buttons
Previous · **Continue** (saves page 1 and creates the account) — never click without the user's OK.

## Widget quirks (how to operate this form)
- Radio buttons are visually hidden; clicking them fails ("outside viewport"). Use `form_input` with `true` on the radio ref,
  or click its `<label for=…>`. **Always read the checked value back afterwards** — once, a label click on the
  Education "In Progress" group selected Yes instead of No. Fields that depend on a radio (End Date, Graduation Date)
  only appear after a real change event, so verify they show/hide as expected.
- Refs change after every "ADD ANOTHER"; re-`find` them. In the repeatable sections the refs follow a pattern per row
  (title, company +2, start +4, end +6, Current Yes +12 / No +14), but confirm before using.
- AJAX dropdowns (Currency, Education, Institution, Major): click the box, click **into the search field inside the
  open dropdown**, then type. If you type before the search field has focus, the text goes into the previously
  focused field (this happened: "INR" was appended to the salary). Re-check that field after.
- Month inputs accept `YYYY-MM` via `form_input`.
- `read_page` with `filter: interactive` returns almost nothing here; use `find` or `read_page` with `ref_id`.

## Page 2 — Questions  (URL `.../CompleteApplication?jobId=…&inRegistration=true`)
Reached after Continue on page 1 (that click creates the account). Buttons: Previous · Save & Finish Later · Continue.

**Standard Koch questions (likely on every Koch job):**
| Question | Type | Answer |
|---|---|---|
| How did you hear about us? * | native select (long list incl. LinkedIn, Naukri, Indeed, Koch Careers, referral…) | LinkedIn |
| Are you at least 18 years of age? * | radio | Yes |
| Previously worked for a Koch affiliate (Georgia-Pacific, INVISTA, Flint Hills, Molex, Guardian…) or Koch contractor? * | radio | No (none on CV) |
| Relatives employed by a Koch affiliate or with pending offers? * | radio | answer_bank |
| Legally authorized to work in the country you're applying in? * | radio | answer_bank |
| Now or in future require visa sponsorship? * | radio | answer_bank |
| Ever signed a non-compete / non-solicitation / confidentiality agreement with a previous employer? * | radio | answer_bank |

**Job-specific screening questions** (differ per job — answer only from the CV; ASK if a named tool isn't on it):
appear as small native multi-select lists (Yes / No) — `form_input` with "Yes" or "No" works.
Molex 197916 asked: 1-3 yrs Data Analytics & Data Engineering · pipelines with Python, SQL, **Snowflake** · Power BI.
- Hidden selects "Automatically identified source" / "Normalized source" — ignore.

## Page 3 — Sign & Submit
- EEO statement + "Certification and Agreement" text: certifies everything (incl. resume) is true; if hired you
  may have to sign a non-solicitation / non-disclosure agreement; eSignature = handwritten signature.
- Given Name (First) / Family Name (Last): **pre-filled** from page 1 — just verify.
- `I Agree *` checkbox = the e-signature. ⚠ Needs the user's explicit OK (it's a legal certification).
- Buttons: Previous · Save & Finish Later · **Submit My Application** (final — only after the user says "submit").
- There is no separate review page; page 3 is the last stop, so do the full review before leaving page 2.
- `I Agree` checkbox: `form_input` true works (name 2459 on job 197916).
- Success page: `.../careers/Success?jobId=…`, heading "Your application has been submitted — Signed. Sealed.
  Delivered." Scroll to that heading before screenshotting the proof. Status later: My Applications in the profile.
- **Full Koch run verified end to end on 2026-11-27 (Molex 197916).** Returning applicants: log in with
  `python tools/passwords.py get --company "Koch"`; page 1 may then come pre-filled — verify instead of re-typing.
