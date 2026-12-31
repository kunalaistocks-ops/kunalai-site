# Inbox format

The morning bot commits one finished story per file:

`newsroom/inbox/YYYY-MM-DD/<slug>.json`

The object uses the blueprint Story schema exactly, plus:

- `body`: the article Markdown, with the sections The signal, What it changes, What to do, What we don't know, and Evidence.
- `ledger`: source-ledger entries for the claims in that story.

Card fields are filled from the story when the page is built. Send them when you have them. If a field is missing, the publisher maps the older names:

- `what_it_means`, or `impact`, otherwise `takeaway`. Shown on the card as What it means.
- `fact`, otherwise the first `fact_claims` item. Shown as What happened.
- `why`, otherwise `why_it_matters`.
- `action`, otherwise `takeaway`.
- `lens`: `opportunity`, or `caution`. `risk` is accepted and stored as `caution`, and the card reads Risk & trust.
- `beat`: `work-money`, `brands-business` or `life-trust`.
- `refreshed_at`: set by the publisher to the time the story passed the gate. Cards and the RSS feed show that date.

A story that fails the gate is held. If nothing passes, the site stays as it was. Naming rules still apply: Emotix, never Miko; no ImagiNxt; What the AI!?; The Human Line by Kunal Mukherjee.

`status` should be `review` or `published`. The publisher sets `published` only after the gate passes.

A source URL must return HTTP 200. A known bot-block such as 403 is noted and is not fatal. Any other failure holds the story.

## Standing publish rules

A story is held, with the reason, unless all of these are true:

- It has at least two independent source domains in `original_source_urls` or the ledger, or at least one source flagged `official: true` on a ledger entry, or a `source_type` that includes `primary`.
- It has a non-empty reader action: one thing the reader can do today. Use `action`, or `takeaway` if `action` is absent.
- Every ledger entry has `full_text_read: true`, recording that the full article or document was read.
- The story has `updates_checked`, an object with a `date` and a `note`, recording that later updates or corrections were checked.

Example ledger flags:

```json
{
  "source_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13543",
  "source_name": "Reserve Bank of India",
  "official": true,
  "full_text_read": true
}
```

```json
"updates_checked": {
  "date": "2027-01-01",
  "note": "Checked the cited sources for a later update or correction."
}
```

## Complete example

This example is the verified launch story on Gemini safeguards and DICGC deposit insurance. Save it as `newsroom/inbox/2026-12-30/ai-encryption-questions-bank-deposit-protection.json`.

```json
{
  "author_id": "kunal-mukherjee",
  "utility_flag": false,
  "startup_flag": false,
  "quote_exact": "",
  "attribution": "",
  "timestamp": "",
  "corroboration": [
    "https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/",
    "https://www.reuters.com/legal/litigation/google-rolls-out-gemini-safeguards-curb-cryptography-risks-2026-12-27/"
  ],
  "confidence": "high",
  "related_ids": [
    "s-dicgc-five-lakh",
    "s-rbi-unauthorised",
    "s-family-scam-plan"
  ],
  "newsletter_id": "",
  "og_image": "https://kunalai.in/og-image.png",
  "corrections": [],
  "status": "published",
  "visual_rights": "Typographic proof card. No stock photography.",
  "homepage_lead": true,
  "evergreen": false,
  "proof_stat": "₹5L",
  "proof_label": "India · deposit insurance",
  "proof_note": "Per depositor, per insured bank, in the same right and capacity. Includes interest. Not fraud insurance.",
  "illustrative": false,
  "id": "s-2026-12-27-encryption-deposits",
  "canonical_slug": "ai-encryption-questions-bank-deposit-protection",
  "headline": "AI is raising new encryption questions. Do you know how your bank deposits are protected?",
  "dek": "Google DeepMind announced Gemini safeguards on 27 December 2026. That is not evidence of a bank breach. India’s deposit insurance rules are worth understanding before you need them.",
  "published_at_ist": "2026-12-27T09:00:00+05:30",
  "updated_at": "2026-12-30T07:30:00+05:30",
  "type": "analysis",
  "beat": "work-money",
  "subbeat": "deposit-insurance",
  "lens": "caution",
  "subject": "Gemini cryptanalysis safeguards and DICGC deposit insurance",
  "original_source_urls": [
    "https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/",
    "https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/",
    "https://dicgc.org.in/guide-to-deposit-insurance",
    "https://www.dicgc.org.in/insured-banks",
    "https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NOTI1506072017.PDF",
    "https://www.cybercrime.gov.in/",
    "https://sancharsaathi.gov.in/"
  ],
  "source_type": "primary+independent",
  "source_pubdate": "2026-12-27",
  "evidence_status": "A",
  "fact_claims": [
    "On 27 December 2026 DeepMind said it had started rolling out cryptanalysis safeguards on Gemini models Carbon and Neon.",
    "DICGC insures each depositor up to ₹5,00,000 for principal and interest in the same right and capacity.",
    "Deposits in different branches of the same bank are aggregated.",
    "State Bank Of India appears on the DICGC insured-bank list updated 21 December 2026.",
    "RBI customer-liability rules for unauthorised electronic transactions are a separate protection from deposit insurance."
  ],
  "why_it_matters": "A technology-risk announcement can be mistaken for a warning about a specific bank. Deposit insurance and fraud liability are different protections.",
  "takeaway": "Check that your bank is on the DICGC insured list, and keep the bank’s official fraud-reporting channel separate from deposit insurance.",
  "who_benefits": "Depositors who know the ₹5 lakh limit, and banks that already sit inside the DICGC scheme.",
  "who_bears_risk": "People who treat deposit insurance as fraud cover, or who share OTPs, PINs or passwords.",
  "what_is_unknown": "This does not establish that any Indian bank is vulnerable, or that a loss is imminent. Rules should be rechecked before acting.",
  "geography": "India, with a global technology signal",
  "seo_title": "AI encryption questions and how bank deposits are protected | kunalai.in",
  "seo_description": "DeepMind’s Gemini safeguards are not evidence of a bank breach. DICGC deposit insurance and RBI fraud-liability rules are different protections.",
  "body": "## The signal\n\nOn 27 December 2026, Google DeepMind said it had started rolling out safeguards on its latest Gemini models, presently named Carbon and Neon, intended to prevent Gemini from being used to break widely used cryptographic schemes. DeepMind also said it would update its Generative AI Prohibited Use Policy so that using its models to reduce the security of widely used cryptography is prohibited. TechCrunch reported the same day that Google was adding guardrails to stop Gemini from weakening cryptography.\n\n## What it changes\n\n**Proven:** DeepMind published a primary announcement about model safeguards. Independent reporting, including TechCrunch, described the same move. DICGC’s guide says each depositor in a bank is insured up to ₹5,00,000 for both principal and interest held in the same right and same capacity. Deposits in different branches of one bank are aggregated. Deposits in different banks are insured separately. The DICGC insured-bank list, updated as on 21 December 2026, includes State Bank Of India.\n\n**Plausible, not proven:** AI-assisted cryptanalysis is a technology-risk signal. DeepMind’s post is not evidence that SBI or any other bank was hacked, and it is not a forecast that deposits will be lost.\n\nDeposit insurance is not fraud insurance. The Reserve Bank of India’s 6 July 2017 directions on customer liability in unauthorised electronic banking transactions deal with a different situation. Liability depends on the circumstances and on how quickly the customer notifies the bank.\n\n## What to do\n\nCheck whether your bank appears on the current DICGC insured-bank list. Know the bank’s official phone, SMS and website channels. If you suspect financial cyber fraud, contact the bank immediately and report it on the National Cyber Crime Reporting Portal. The Department of Telecommunications’ Sanchar Saathi site tells victims to report on cyber-crime helpline 1930 or cybercrime.gov.in. Never share OTPs, PINs or passwords.\n\nThis is general public information, not personal financial advice. There is no recommendation to withdraw money or change banks.\n\n## What we don't know\n\nThe DeepMind announcement does not say that any named Indian bank is vulnerable. It does not set a date by which current cryptography will fail. DICGC cover applies in the events described in its guide, including liquidation or specified RBI directions, not to every fraud loss.\n\n## Evidence\n\n- [DeepMind: Dedicated cryptanalysis safeguards for Gemini, 27 December 2026](https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/)\n- [TechCrunch: Google says it’s adding guardrails to prevent Gemini from weakening cryptography, 27 December 2026](https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/)\n- [DICGC: A guide to deposit insurance](https://dicgc.org.in/guide-to-deposit-insurance)\n- [DICGC: List of insured banks, updated 21 December 2026](https://www.dicgc.org.in/insured-banks)\n- [RBI: Customer protection — limiting liability in unauthorised electronic banking transactions, 6 July 2017](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NOTI1506072017.PDF)\n- [National Cyber Crime Reporting Portal](https://www.cybercrime.gov.in/)\n- [Sanchar Saathi: cyber-crime helpline 1930](https://sancharsaathi.gov.in/)\n",
  "ledger": [
    {
      "claim": "On 27 December 2026 DeepMind said it had started rolling out cryptanalysis safeguards on Gemini models Carbon and Neon.",
      "source_url": "https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/",
      "source_name": "Google DeepMind",
      "published_date": "2026-12-27",
      "scope": "Model safeguards announcement, not evidence of a bank breach.",
      "corroboration": [
        "https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/"
      ],
      "evidence_grade": "A"
    }
  ]
}
```
