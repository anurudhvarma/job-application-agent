# Form note: Disney (The Walt Disney Company) — Phenom "hvhapply" single-page flow

- **Recognize it:** `join.disneycareers.com/global/en/hvhapply?jobSeqNo=TWNTWDUS<jobId>EXTERNALENGLOBAL`; job page
  `join.disneycareers.com/global/en/job/<jobId>/<slug>`. Workday back end, Phenom front end. **No account needed.**
- **Tested:** 2026-11-30, Senior Data Engineer I (10164922), Bangalore. Submitted end-to-end.
- **Widgets:** text inputs → native setter + input/change/blur. Dropdowns are **PrimeVue** (`.p-dropdown`, `[role=combobox]`
  with `aria-label` = the label): click the `.p-dropdown` root, then click `[role=listbox] [role=option]`. Radios/checkboxes → `.click()`.
  Next/Submit = `main button` with that text; wait ~6 s after Next (shows "Loading...").
- **Resume:** user uploads first ("Upload Resume"); the parser fills name, city, email, phone and the whole Experience/Education page.

## Steps
1. **My Information** — Upload Resume * · Country/Region * (India) · Prefix (Mr./…) · Given Name * · Middle · Family Name ·
   Local names · Suffix · Preferred name · Address Line 1 * · Line 2/3 · City * · Postal Code * · State (dropdown) · Email * ·
   Country Code * (+91) · Phone * (**parser gives 9170…: strip to 10 digits**) ·
   How did you hear * (**no LinkedIn** → "Job Board"; options: Agency/Vendor, Career Event, Email, Employee Referral/Word of Mouth,
   Job Board, Organization, Print, Radio, Search Engine/Internet, Sign/Billboard, Social Media, Talent Community) ·
   Ever employed by TWDC/affiliates * ("I am NOT a current or former employee") ·
   ⚠ Consents (ask per company): privacy/Terms checkbox * · use data for other Disney jobs * (Yes/No) ·
   company news/talent-community emails * (Yes/No → No) · SMS and WhatsApp checkboxes (→ unticked; **WhatsApp was pre-ticked** — check!).
2. **My Experience** — Work Experience entries (title *, company *, location, From/To `MM/YYYY`, currently work here, description):
   **max 3 entries, no Add button** → keep the 3 data roles. Education: school *, Degree * (free text), **Field of Study free text**
   (no duplicate problem), Start/End year. Languages: "+ Add Language" → dropdown (only "English (United States)").
   Skills (comma separated, parsed). Website/Demo Reel (optional, n/a).
3. **Additional Questions** (radios yes/no/dont_know) — legally authorized * · expected annual salary * (text: "1000000 INR per year") ·
   interviewed by TWDC before * · Government Official (self/close relatives, 3 yrs) * · referred by TWDC employee/official * ·
   business interest competing/dealing with TWDC * · also employee/director elsewhere if hired * — all in the answer bank.
4. **Voluntary Disclosure** — gender * (Man / Woman / Prefer not to respond) · ⚠ Terms & Conditions certification *
   "I have read and agree to the above" (ask per company).
5. **Final page** — "Wait, the fireworks are about to begin!" + **Submit** (no review summary — post the field table in chat).
   After Submit the browser pane closed before a confirmation page loaded; confirmation came by **email**. Ask the user to
   check email if the page doesn't confirm.
