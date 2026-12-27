# Multilingual & RTL Form QA Inspector

A lightweight, zero-dependency Python CLI and library that inspects public HTML pages for **real intake-form quality issues** — without mistaking search bars or rating widgets for lead forms.

Built directly from real audit bugs encountered while reviewing English, Arabic, and Urdu websites:
- Separates **real enquiry/booking forms** from search bars (`name="s"` / `name="q"`), category dropdowns, and empty `<form>` tags.
- Checks root `lang` and `dir="rtl"` attributes for Arabic/Urdu pages.
- Flags generic contact forms (`name/email/phone/message`) vs structured intake fields (e.g., origin/cargo/date or doctor/service).
- Detects **multi-year copyright ranges** accurately (`2013-2022`, not truncated to `2013`).
- Flags **WhatsApp + web-form coexistence** (duplicate reception handling risk).
- Filters asset/JS email regex false positives (e.g., `@2x.webp`, `@11.js`).

- **Built by:** [ValenGrid](https://valengrid.com) · [Arsalan Khan](https://www.linkedin.com/in/arsalankhan06/)
- **Companion demos:** [enrolment-idempotency-demo](https://github.com/valengrid/enrolment-idempotency-demo) · [intake-triage-boundary-demo](https://github.com/valengrid/intake-triage-boundary-demo)

## Run Tests
```bash
python3 -m unittest discover -s tests -v
```

## License
MIT
