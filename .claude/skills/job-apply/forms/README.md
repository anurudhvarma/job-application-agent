# Form notes

One note per company site or hiring system (ATS). Read the matching note **before** filling a form.

| Note | Applies to | Recognize by | Status |
|---|---|---|---|
| `koch.md` | Koch Industries + affiliates (e.g. Molex) — Avature ATS | `koch.avature.net`; steps Your Information → Questions → Sign & Submit | Page 1 tested 2026-11-27 |
| `pwc.md` | PwC firms incl. Acceleration Centres India — Phenom apply flow | `jobs-ta.pwc.com/global/en/apply?jobSeqNo=PACPACGLOBAL…WD…`; steps My Information → My Experience → App Questions 1/2, 2/2 → Voluntary Disclosures → Review | All 6 steps mapped 2026-11-30 |
| `disney.md` | The Walt Disney Company — Phenom single-page apply | `join.disneycareers.com/.../hvhapply?jobSeqNo=TWNTWDUS…`; no account; PrimeVue dropdowns | Submitted 2026-11-30 |
| `workday.md` | Any company on Workday (tested: Cardinal Health) | URL contains `myworkdayjobs.com`; "Autofill with Resume / Apply Manually"; Create Account per company | All 7 steps mapped 2026-11-30 |

## Patterns seen so far (apply to unknown forms too)
- **Consent questions** (SMS, marketing emails, talent community) are often *required* radios — answer from the answer bank (No).
- **Privacy / terms "I Agree"** checkboxes are required — always ASK first (SKILL.md rule 8).
- **Salary** fields are often numerals-only with separate currency and period controls.
- **State/Province** dropdowns load only after Country is chosen — fill Country first.
- **Education** is often a degree-level dropdown, not free text — choose the closest level.
- **Employment** is repeatable (ADD ANOTHER); dates are month pickers; "Current?" reveals or hides End Date.

- **Resume parsers**: some forms (PwC) parse the uploaded CV into experience/education/skills — upload first, then check rather than retype.
- **Conditional fields** appear after a choice (e.g. "Source" after "Job Posting Sites") — re-read the page after each select.

- **Framework forms may ignore `form_input`** (PwC/Phenom): if Next does nothing, re-set values with native setter + input/change/blur events.

## Adding a new note
Copy the shape of `koch.md`: how to recognize it, account needs, sections in order with field / type / value,
then quirks. Save screenshots under `screenshots/<name>/`.
