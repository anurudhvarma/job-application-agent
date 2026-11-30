# Form note: Workday (any company on `*.myworkdayjobs.com`)

- **Recognize it:** `<company>.wd1|wd3|wd5.myworkdayjobs.com/<site>/job/<loc>/<Title>_<reqId>/apply`. Company career pages
  (e.g. jobs.cardinalhealth.com) link "Apply" straight there. Footer "© Workday, Inc."
- **Tested:** 2026-11-30, Cardinal Health Data Engineer 20191051 (`cardinalhealth.wd1.myworkdayjobs.com/EXT`). All steps mapped; submitted end-to-end.
- **Account per company tenant** (each company's Workday is separate). Start page: "Autofill with Resume" / "Apply Manually" /
  "Use My Last Application" (reuses last resume + answers on the SAME tenant — use it for repeat applications there).
  Choosing one → **Create Account**: Email, Password, Verify New Password, **"Agree" checkbox (Applicant Privacy Notice)** →
  ASK first (rule 8 + account rule); then `tools/passwords.py new --company "<Company>" --url "<tenant URL>"`, user pastes.
  Cardinal Health: no email verification, signed straight in. Existing account → "Sign In" + `passwords.py get`.
- **Resume upload** (step 1 "Autofill with Resume"): user must pick the file (tools can't attach). Then "Continue".

## Widgets & how to fill (Workday ignores plain `form_input`)
- Every field is wrapped in `[data-automation-id="formField-<name>"]`; label = its `label`/`legend`.
- **Text inputs:** native value setter + `input`/`change`/`blur` events.
- **Single-select dropdowns:** `button[aria-haspopup]` → click → options are `[role=listbox] [role=option]` → click the one whose text matches.
- **Search/multiselect prompts** (Source, Field of Study, Skills, phone code): click → `[role=option]` list → click.
- **Radios:** `input[type=radio]` with `label[for=id]` text Yes/No → `.click()`.
- **Date fields:** three spinbuttons (Month/Day/Year, `dateSectionMonth-input` …). Click "Month" (find → spinbutton "Month") and
  `type` `MMDDYYYY` — it auto-advances. Month/year fields in experience: `M / YYYY`.
- **Next:** `[data-automation-id="pageFooterNextButton"]` ("Save and Continue"). Errors: `[data-automation-id="errorMessage"]`.
  On the last step the same footer button becomes **Submit** — never click it without the user's "submit".
- Wait ~4-5 s after Next; the progress bar updates before the new page renders.

## Steps (Cardinal Health; other tenants vary in the question pages)
1. **Autofill with Resume** — upload.
2. **My Information** — How Did You Hear About Us? * (prompt list: LinkedIn exists) · Previously worked for <Company>? * (radio) ·
   Country * · First/Last Name * (**parser gives ALL CAPS — fix**) · Local names · Address Line 1 · City · Postal Code ·
   Phone Device Type * (Cell) · Country Phone Code * · Phone Number * (**parser puts +91 in the number — strip to 10 digits**) · Extension.
3. **My Experience** — Work Experience (repeatable): Job Title *, **Company * (parser left ALL blank)**, Location, I currently work here,
   From * / To *, Role Description (**parser mangled 2 of 4 — replace with CV bullets**). Education: School *, **Degree * (dropdown:
   GED/High School/Associates/Bachelors/Masters/Doctorate/Certificate/Some College — parser doesn't set it)**, Field of Study (prompt),
   GPA, From/To years (parser may misplace years). Skills (parser suggests ~15). Resume/CV (already attached). Websites (optional).
4. **Application Questions 1 of 2** (tenant-specific; Cardinal Health's 12, all Yes/No dropdowns unless noted) — all in answer bank:
   background check, criminal record check, drug screen/medical exam, 18+, authorized to work + documents, random drug test,
   non-compete, ever employee/contractor/temp, years of experience (bands: 3-6 / 6-10 …), highest education (long labels:
   "Master's Degree"), English proficiency (Beginner…Advanced…Fluent), sponsorship.
5. **Application Questions 2 of 2** — Global Privacy Notice consent: **one required date field — entering today's date = consent**
   to retention for future opportunities (+ country riders for AU/MX/KR/CN). ⚠ ASK (rule 8).
6. **Voluntary Disclosures** — here only Terms and Conditions riders (AU/KR/MX) + required checkbox
   "I consent to Cardinal Health retaining my information for other position(s) consideration." ⚠ ASK (same consent as step 5).
   No gender/ethnicity questions on this India tenant; other tenants/countries may add them (answer bank → Voluntary).
7. **Review** — read-only summary of everything; footer button = **Submit** (final).
   Back to edit: footer "Back" (`pageFooterBackButton`) step by step; then Save and Continue forward again.
8. **After Submit** → Candidate Home (`/jobTasks/completed/application`) with dialog **"Application Submitted"**
   (+ optional SMS opt-in tip — ignore, answer bank: SMS = No). Track under "My Applications".

## Quirks
- **Education entries with the SAME Field of Study collapse** — Workday keeps only one of them on save (Master's and Bachelor's both
  "Mechanical Engineering" → one degree vanished from Review). Give Field of Study to the higher degree and leave the
  other blank, or use a different valid field. Always confirm BOTH degrees on Review.
- **Field of Study** is a search dialog (mobile layout: full-screen "Field of Study" + Search box + radio results + Done).
  Scripted value-setting doesn't trigger the search — click the field, click the Search box, `type` the text, press Enter, click
  the result. Search "Advanced Mechanical Engineering with Management" → no match; "Mechanical Engineering" works.
- **Location** in Work Experience is a plain text box (no picker) — type the city (see profile "Job locations").
- Resume parser is weaker than PwC's: always re-check company names, descriptions, degree, years, name case, phone.
- `read_page` only lists visible elements — use `javascript_tool` to read all fields at once.
