#!/usr/bin/env python3
"""Write the launch set of verified evergreen and recent stories.

Facts come only from the linked primary or corroborating pages checked on 30 December 2026.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from story_io import STORIES, dump_story

AUTHOR = "kunal-mukherjee"


def story(**kwargs):
    body = kwargs.pop("body")
    meta = {
        "author_id": AUTHOR,
        "utility_flag": False,
        "startup_flag": False,
        "quote_exact": "",
        "attribution": "",
        "timestamp": "",
        "corroboration": [],
        "confidence": "high",
        "related_ids": [],
        "newsletter_id": "",
        "og_image": "https://kunalai.in/og-image.png",
        "corrections": [],
        "status": "published",
        "visual_rights": "Typographic proof card. No stock photography.",
        "homepage_lead": False,
        "evergreen": False,
        "proof_stat": "",
        "proof_label": "",
        "proof_note": "",
        "illustrative": False,
    }
    meta.update(kwargs)
    return meta, body


STORIES_DATA = []


def add(meta, body):
    STORIES_DATA.append((meta, body))


m, b = story(
    id="s-2026-12-27-encryption-deposits",
    canonical_slug="ai-encryption-questions-bank-deposit-protection",
    headline="AI is raising new encryption questions. Do you know how your bank deposits are protected?",
    dek="Google DeepMind announced Gemini safeguards on 27 December 2026. That is not evidence of a bank breach. India’s deposit insurance rules are worth understanding before you need them.",
    published_at_ist="2026-12-27T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="analysis",
    beat="work-money",
    subbeat="deposit-insurance",
    lens="caution",
    subject="Gemini cryptanalysis safeguards and DICGC deposit insurance",
    original_source_urls=[
        "https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/",
        "https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/",
        "https://dicgc.org.in/guide-to-deposit-insurance",
        "https://www.dicgc.org.in/insured-banks",
        "https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NOTI1506072017.PDF",
        "https://www.cybercrime.gov.in/",
        "https://sancharsaathi.gov.in/",
    ],
    source_type="primary+independent",
    source_pubdate="2026-12-27",
    corroboration=[
        "https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/",
        "https://www.reuters.com/legal/litigation/google-rolls-out-gemini-safeguards-curb-cryptography-risks-2026-12-27/",
    ],
    evidence_status="A",
    fact_claims=[
        "On 27 December 2026 DeepMind said it had started rolling out cryptanalysis safeguards on Gemini models Carbon and Neon.",
        "DICGC insures each depositor up to ₹5,00,000 for principal and interest in the same right and capacity.",
        "Deposits in different branches of the same bank are aggregated.",
        "State Bank Of India appears on the DICGC insured-bank list updated 21 December 2026.",
        "RBI customer-liability rules for unauthorised electronic transactions are a separate protection from deposit insurance.",
    ],
    why_it_matters="A technology-risk announcement can be mistaken for a warning about a specific bank. Deposit insurance and fraud liability are different protections.",
    takeaway="Check that your bank is on the DICGC insured list, and keep the bank’s official fraud-reporting channel separate from deposit insurance.",
    who_benefits="Depositors who know the ₹5 lakh limit, and banks that already sit inside the DICGC scheme.",
    who_bears_risk="People who treat deposit insurance as fraud cover, or who share OTPs, PINs or passwords.",
    what_is_unknown="This does not establish that any Indian bank is vulnerable, or that a loss is imminent. Rules should be rechecked before acting.",
    geography="India, with a global technology signal",
    seo_title="AI encryption questions and how bank deposits are protected | kunalai.in",
    seo_description="DeepMind’s Gemini safeguards are not evidence of a bank breach. DICGC deposit insurance and RBI fraud-liability rules are different protections.",
    homepage_lead=True,
    proof_stat="₹5L",
    proof_label="India · deposit insurance",
    proof_note="Per depositor, per insured bank, in the same right and capacity. Includes interest. Not fraud insurance.",
    related_ids=["s-dicgc-five-lakh", "s-rbi-unauthorised", "s-family-scam-plan"],
    body="""## The signal

On 27 December 2026, Google DeepMind said it had started rolling out safeguards on its latest Gemini models, presently named Carbon and Neon, intended to prevent Gemini from being used to break widely used cryptographic schemes. DeepMind also said it would update its Generative AI Prohibited Use Policy so that using its models to reduce the security of widely used cryptography is prohibited. TechCrunch reported the same day that Google was adding guardrails to stop Gemini from weakening cryptography.

## What it changes

**Proven:** DeepMind published a primary announcement about model safeguards. Independent reporting, including TechCrunch, described the same move. DICGC’s guide says each depositor in a bank is insured up to ₹5,00,000 for both principal and interest held in the same right and same capacity. Deposits in different branches of one bank are aggregated. Deposits in different banks are insured separately. The DICGC insured-bank list, updated as on 21 December 2026, includes State Bank Of India.

**Plausible, not proven:** AI-assisted cryptanalysis is a technology-risk signal. DeepMind’s post is not evidence that SBI or any other bank was hacked, and it is not a forecast that deposits will be lost.

Deposit insurance is not fraud insurance. The Reserve Bank of India’s 6 July 2017 directions on customer liability in unauthorised electronic banking transactions deal with a different situation. Liability depends on the circumstances and on how quickly the customer notifies the bank.

## What to do

Check whether your bank appears on the current DICGC insured-bank list. Know the bank’s official phone, SMS and website channels. If you suspect financial cyber fraud, contact the bank immediately and report it on the National Cyber Crime Reporting Portal. The Department of Telecommunications’ Sanchar Saathi site tells victims to report on cyber-crime helpline 1930 or cybercrime.gov.in. Never share OTPs, PINs or passwords.

This is general public information, not personal financial advice. There is no recommendation to withdraw money or change banks.

## What we don't know

The DeepMind announcement does not say that any named Indian bank is vulnerable. It does not set a date by which current cryptography will fail. DICGC cover applies in the events described in its guide, including liquidation or specified RBI directions, not to every fraud loss.

## Evidence

- [DeepMind: Dedicated cryptanalysis safeguards for Gemini, 27 December 2026](https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/)
- [TechCrunch: Google says it’s adding guardrails to prevent Gemini from weakening cryptography, 27 December 2026](https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/)
- [DICGC: A guide to deposit insurance](https://dicgc.org.in/guide-to-deposit-insurance)
- [DICGC: List of insured banks, updated 21 December 2026](https://www.dicgc.org.in/insured-banks)
- [RBI: Customer protection — limiting liability in unauthorised electronic banking transactions, 6 July 2017](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NOTI1506072017.PDF)
- [National Cyber Crime Reporting Portal](https://www.cybercrime.gov.in/)
- [Sanchar Saathi: cyber-crime helpline 1930](https://sancharsaathi.gov.in/)
""",
)
add(m, b)

m, b = story(
    id="s-ilo-one-in-four",
    canonical_slug="ilo-one-in-four-workers-genai-exposure",
    headline="One in four workers is in a job with some generative AI exposure. That is not a prediction of unemployment.",
    dek="The ILO’s 20 May 2025 update says most jobs are more likely to be transformed than made redundant, because human input is still needed.",
    published_at_ist="2025-05-20T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="explainer",
    beat="work-money",
    subbeat="jobs",
    lens="caution",
    subject="ILO generative AI occupational exposure",
    original_source_urls=["https://www.ilo.org/publications/generative-ai-and-jobs-2025-update"],
    source_type="primary",
    source_pubdate="2025-05-20",
    corroboration=["https://www.ilo.org/resource/news/new-ilo-brief-explains-what-ai-exposure-indicators-reveal-about-jobs"],
    evidence_status="A",
    fact_claims=[
        "ILO’s 20 May 2025 brief says one in four workers worldwide are in an occupation with some degree of GenAI exposure.",
        "The same brief says most jobs will be transformed rather than made redundant.",
    ],
    why_it_matters="Exposure scores describe tasks. They do not tell you that your job will disappear.",
    takeaway="List the tasks in your own week and mark which ones need judgement, a customer, or a sign-off.",
    who_benefits="Workers who can show the tasks that still need a person.",
    who_bears_risk="People who treat an exposure score as a layoff forecast.",
    what_is_unknown="The ILO does not convert the one-in-four figure into a count of jobs that will be lost in India or anywhere else.",
    geography="Global",
    seo_title="ILO: one in four workers, generative AI exposure | kunalai.in",
    seo_description="ILO says one in four workers are in occupations with some generative AI exposure, and most jobs are more likely to change than vanish.",
    evergreen=True,
    proof_stat="1 in 4",
    proof_label="ILO · May 2025",
    proof_note="Workers in an occupation with some generative AI exposure. Not a job-loss forecast.",
    quote_exact="One in four workers across the world are in an occupation with some degree of GenAI exposure, but because of the continued need for human input, most jobs will be transformed rather than made redundant.",
    attribution="International Labour Organization",
    body="""## The signal

On 20 May 2025 the International Labour Organization published *Generative AI and jobs: A 2025 update*. The brief says one in four workers across the world are in an occupation with some degree of generative AI exposure. It also says that because of the continued need for human input, most jobs will be transformed rather than made redundant.

## What it changes

**Proven:** The ILO measured potential occupational exposure, using task-level data at the 6-digit occupational level. The 2025 mean automation score was 0.29, slightly below 0.30 in 2023.

**Plausible, not proven:** Exposure can change how a job is done. It is not a count of people who will lose work.

## What to do

Write down ten tasks from last week. Mark each one as routine or judgement. Ask which routine task a tool could draft, and which judgement task still needs you.

## What we don't know

The brief does not give an India-only unemployment number. A later ILO note, published 17 April 2026, says exposure indicators should not be read on their own as predictions of job losses.

## Evidence

- [ILO: Generative AI and jobs, 20 May 2025](https://www.ilo.org/publications/generative-ai-and-jobs-2025-update)
- [ILO: What AI exposure indicators reveal about jobs, 17 April 2026](https://www.ilo.org/resource/news/new-ilo-brief-explains-what-ai-exposure-indicators-reveal-about-jobs)
""",
)
add(m, b)

m, b = story(
    id="s-ilo-exposure-not-forecast",
    canonical_slug="ilo-ai-exposure-indicators-are-not-job-loss-forecasts",
    headline="AI exposure scores are early signals. The ILO says they are not forecasts of job losses.",
    dek="A 17 April 2026 ILO brief says exposure measures capture what AI could do, not what will happen in a real labour market.",
    published_at_ist="2026-04-17T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="explainer",
    beat="work-money",
    subbeat="jobs",
    lens="caution",
    subject="ILO AI exposure measurement limits",
    original_source_urls=["https://www.ilo.org/resource/news/new-ilo-brief-explains-what-ai-exposure-indicators-reveal-about-jobs"],
    source_type="primary",
    source_pubdate="2026-04-17",
    evidence_status="A",
    fact_claims=[
        "ILO says AI exposure indicators should not be interpreted on their own as predictions of job losses or labour market outcomes.",
        "The brief says the measures capture what AI could do, not what will happen in practice.",
    ],
    why_it_matters="A high exposure score can alarm a team even when hiring, wages and adoption have not moved.",
    takeaway="If someone quotes an AI exposure score at work, ask what labour-market evidence sits beside it.",
    who_benefits="Managers who separate a research signal from a staffing decision.",
    who_bears_risk="Workers who are told a score is a forecast.",
    what_is_unknown="The brief does not estimate how many jobs will change in any one country.",
    geography="Global",
    seo_title="ILO: AI exposure is not a job-loss forecast | kunalai.in",
    seo_description="The ILO says AI exposure indicators are early signals, not predictions of job losses.",
    evergreen=True,
    body="""## The signal

On 17 April 2026 the ILO published a research brief on AI exposure indicators. It says these measures should not be interpreted, on their own, as predictions of job losses or labour market outcomes.

## What it changes

**Proven:** The ILO says results vary with the method. Older automation measures pointed to lower-skilled routine jobs. Newer capability measures instead flag higher-skilled cognitive occupations, including business, finance, computing and education. The brief says the measures rely on static task descriptions and do not account for cost or adoption constraints.

**Plausible, not proven:** A role can be highly exposed and still keep hiring if firms adopt slowly or redesign the work.

## What to do

When a headline uses an exposure score, look for a second fact: employment, wages, vacancies or actual tool use in that occupation.

## What we don't know

The brief does not say which Indian occupations will shrink. It asks for exposure scores to be combined with evidence on employment, wages and job transitions.

## Evidence

- [ILO: New ILO brief explains what AI exposure indicators reveal about jobs, 17 April 2026](https://www.ilo.org/resource/news/new-ilo-brief-explains-what-ai-exposure-indicators-reveal-about-jobs)
""",
)
add(m, b)

m, b = story(
    id="s-iab-ai-ad-gap",
    canonical_slug="ai-generated-advertising-trust-gap-disclosure",
    headline="AI-generated advertising has a trust problem. What can brands do?",
    dek="IAB’s January 2026 study found ad executives far more sure that younger consumers like AI ads than those consumers actually are. Disclosure was one of the few levers that helped.",
    published_at_ist="2026-01-15T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="analysis",
    beat="brands-business",
    subbeat="advertising",
    lens="caution",
    subject="IAB AI Ad Gap 2026",
    original_source_urls=["https://www.iab.com/insights/the-ai-gap-widens/"],
    source_type="primary",
    source_pubdate="2026-01-15",
    evidence_status="A",
    fact_claims=[
        "IAB surveyed more than 500 Gen Z and Millennial consumers and 100 advertising executives.",
        "82% of ad executives believed those consumers felt positive about AI-generated ads; 45% of consumers said they did.",
        "73% of the consumer respondents said knowing an ad was made with AI would increase or not change purchase likelihood.",
    ],
    why_it_matters="A brand can save production time and still lose trust if the audience reads the ad as inauthentic.",
    takeaway="Test disclosure and customer perception, not only production speed.",
    who_benefits="Brands that treat disclosure as a trust tool.",
    who_bears_risk="Teams that use AI mainly to cut cost and skip the audience check.",
    what_is_unknown="The study is US Gen Z and Millennial consumers, not a census of Indian shoppers.",
    geography="United States sample, relevant to brand teams everywhere",
    seo_title="AI ads and the trust gap: what IAB found | kunalai.in",
    seo_description="IAB found a widening gap between ad executives and younger consumers on AI-generated advertising. Disclosure can narrow it.",
    evergreen=True,
    proof_stat="37 pts",
    proof_label="IAB · January 2026",
    proof_note="Gap between executives who thought younger consumers felt positive about AI ads, and consumers who actually did.",
    body="""## The signal

On 15 January 2026 IAB published *The AI Ad Gap Widens*, with Sonata Insights. The study surveyed more than 500 Gen Z and Millennial consumers and 100 advertising executives.

## What it changes

**Proven:** 83% of ad executives said their company had deployed AI in the creative process, up from 60% in 2024. 82% of executives believed Gen Z and Millennial consumers felt very or somewhat positive about AI-generated ads. 45% of those consumers said they did. The gap widened from 32 points in 2024 to 37 points in 2026. 73% of consumer respondents said knowing an ad was created with AI would either increase or not change their likelihood to purchase.

**Plausible, not proven:** Disclosure can help trust. It does not replace a good product or a true claim.

## What to do

Before the next AI-assisted campaign, ask a small set of customers two questions: did they notice AI, and did disclosure change how they felt about the brand?

## What we don't know

The sample is younger US consumers. It does not measure every Indian category. IAB also notes that fewer than half of advertisers who use generative AI always disclose.

## Evidence

- [IAB: The AI Ad Gap Widens, 15 January 2026](https://www.iab.com/insights/the-ai-gap-widens/)
""",
)
add(m, b)

m, b = story(
    id="s-kantar-ai-visibility",
    canonical_slug="marketers-invest-in-ai-visibility-consumers-still-cautious",
    headline="Marketers are putting money into AI recommendations. Only 23% of consumers trust them.",
    dek="Kantar’s Media Reactions 2026 study says a net 75% of marketers plan to increase investment in AI assistants, while consumer trust in those recommendations stays low.",
    published_at_ist="2026-10-02T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="analysis",
    beat="brands-business",
    subbeat="search-discovery",
    lens="caution",
    subject="Kantar Media Reactions 2026",
    original_source_urls=["https://www.kantar.com/press-center/net-75-percent-of-marketers-plan-to-increase-investment-in-ai-visibility"],
    source_type="primary",
    source_pubdate="2026-10-02",
    evidence_status="B",
    fact_claims=[
        "Kantar interviewed over 800 senior marketers and 23,000 consumers.",
        "A net 75% of marketers plan to increase investment in AI assistants in 2027.",
        "32% of consumers use AI assistants to research brands and products; 23% trust their recommendations.",
    ],
    why_it_matters="A brand can buy visibility in AI answers and still meet a shopper who does not trust the answer.",
    takeaway="Ask how customers actually find you today, then test whether an AI assistant names you accurately.",
    who_benefits="Brands that measure recommendation quality, not only spend.",
    who_bears_risk="Teams that treat marketer intention as consumer demand.",
    what_is_unknown="Kantar’s release does not publish the full questionnaire or country splits on this page.",
    geography="Global study",
    seo_title="Kantar: marketers invest in AI visibility, consumers stay cautious | kunalai.in",
    seo_description="Kantar says a net 75% of marketers plan to raise AI-assistant investment, while 23% of consumers trust AI brand recommendations.",
    quote_exact="There's a lot of money moving towards AI on the assumption people will use it the way the industry expects.",
    attribution="Gonca Bubani, global director, media at Kantar",
    body="""## The signal

On 2 October 2026 Kantar published findings from Media Reactions 2026, based on interviews with over 800 senior marketers and 23,000 consumers. A net 75% of marketers plan to increase investment in AI assistants in 2027. Only 32% of consumers said they use AI assistants to research brands and products, and only 23% trust their recommendations.

## What it changes

**Proven as a Kantar finding:** The company reports a gap between marketing investment and consumer trust. This page is Kantar’s own release, so the figures are labeled as the firm’s study.

**Plausible, not proven:** Brands that ignore how people check an AI answer may pay for visibility that does not convert.

## What to do

Pick one product. Ask an AI assistant how it describes the product, then compare that answer with your own site and with a customer’s words.

## What we don't know

The press release does not show every market cut. Trust can also depend on the brand, the source of the answer and how the answer is presented, as Kantar itself notes.

## Evidence

- [Kantar: Net 75% of marketers plan to increase investment in AI visibility, 2 October 2026](https://www.kantar.com/press-center/net-75-percent-of-marketers-plan-to-increase-investment-in-ai-visibility)
""",
)
add(m, b)

m, b = story(
    id="s-dicgc-five-lakh",
    canonical_slug="dicgc-five-lakh-deposit-insurance-explained",
    headline="₹5 lakh is a deposit-insurance limit, not a promise that every bank loss is covered.",
    dek="DICGC insures eligible deposits up to ₹5 lakh, principal plus interest, per depositor per insured bank in the same right and capacity.",
    published_at_ist="2026-12-21T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="explainer",
    beat="work-money",
    subbeat="deposit-insurance",
    lens="caution",
    subject="DICGC deposit insurance rules",
    original_source_urls=[
        "https://dicgc.org.in/guide-to-deposit-insurance",
        "https://www.dicgc.org.in/insured-banks",
    ],
    source_type="official-primary",
    source_pubdate="2026-12-21",
    evidence_status="A",
    fact_claims=[
        "DICGC insures each depositor up to ₹5,00,000 for principal and interest in the same right and capacity.",
        "Deposits in different branches of the same bank are aggregated.",
        "Deposits in different banks are insured separately.",
        "The insured-bank list was updated as on 21 December 2026.",
    ],
    why_it_matters="People often hear the ₹5 lakh figure without the conditions that decide how it is counted.",
    takeaway="Add up deposits held in the same right and capacity at one bank, including interest, then check the insured-bank list.",
    who_benefits="Depositors who know how the limit is counted.",
    who_bears_risk="People who assume each branch or each account has a fresh ₹5 lakh cover.",
    what_is_unknown="Cover is not the same as instant payment after a fraud. DICGC describes payment through a liquidator or transferee bank in the events its guide lists.",
    geography="India",
    seo_title="DICGC ₹5 lakh deposit insurance, explained | kunalai.in",
    seo_description="DICGC covers eligible deposits up to ₹5 lakh principal and interest per depositor per insured bank in the same right and capacity.",
    evergreen=True,
    proof_stat="₹5L",
    proof_label="DICGC",
    proof_note="Principal and interest. Same right and capacity. One insured bank.",
    body="""## The signal

DICGC’s guide to deposit insurance says each depositor in a bank is insured up to ₹5,00,000 for both principal and interest held in the same right and same capacity. The insured-bank list on DICGC’s site was updated as on 21 December 2026.

## What it changes

**Proven:** Savings, fixed, current and recurring deposits are generally covered, with listed exceptions such as government deposits and inter-bank deposits. Different branches of the same bank do not multiply the cover. Different banks are assessed separately. Joint accounts follow the name-order rules in the guide.

**Plausible, not proven:** Knowing the limit helps a household plan. It does not describe what happens in every fraud case.

## What to do

Open the current insured-bank list and confirm your bank is on it. Then add the deposits you hold there in the same right and capacity.

This is public information from DICGC, not personal financial advice.

## What we don't know

The guide does not turn deposit insurance into a guarantee against cyber fraud. Fraud recovery follows other rules, including RBI directions on unauthorised electronic transactions.

## Evidence

- [DICGC: A guide to deposit insurance](https://dicgc.org.in/guide-to-deposit-insurance)
- [DICGC: List of insured banks, updated 21 December 2026](https://www.dicgc.org.in/insured-banks)
""",
)
add(m, b)

m, b = story(
    id="s-rbi-unauthorised",
    canonical_slug="rbi-unauthorised-transaction-liability-is-not-deposit-insurance",
    headline="If money leaves your account without permission, RBI liability rules apply. Deposit insurance does not.",
    dek="The Reserve Bank’s 2017 directions limit customer liability in unauthorised electronic transactions. The outcome depends on fault and on how quickly the customer tells the bank.",
    published_at_ist="2017-07-06T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="explainer",
    beat="work-money",
    subbeat="fraud",
    lens="caution",
    subject="RBI customer liability in unauthorised electronic transactions",
    original_source_urls=["https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NOTI1506072017.PDF"],
    source_type="official-primary",
    source_pubdate="2017-07-06",
    evidence_status="A",
    fact_claims=[
        "RBI circular DBR.No.Leg.BC.78/09.07.005/2017-18 dated 6 July 2017 sets customer liability rules for unauthorised electronic banking transactions.",
        "Zero liability can apply when the fault is the bank’s, or in a third-party breach if the customer notifies the bank within three working days of the bank’s communication.",
        "If the customer shared payment credentials, the customer bears the loss until the unauthorised transaction is reported.",
    ],
    why_it_matters="A fraud loss and a bank failure are different events, with different protections.",
    takeaway="Turn on transaction alerts, and tell the bank immediately through an official channel if a debit looks wrong.",
    who_benefits="Customers who report quickly and do not share credentials.",
    who_bears_risk="Customers who share OTPs, PINs or passwords, or who delay reporting.",
    what_is_unknown="If reporting is delayed beyond seven working days, liability follows the bank’s board-approved policy. Check the current policy of your own bank.",
    geography="India",
    seo_title="RBI rules on unauthorised bank transactions | kunalai.in",
    seo_description="RBI’s 2017 directions limit customer liability in unauthorised electronic transactions. They are not deposit insurance.",
    evergreen=True,
    body="""## The signal

On 6 July 2017 the Reserve Bank of India issued directions on limiting customer liability in unauthorised electronic banking transactions. The circular asks banks to give customers 24x7 ways to report an unauthorised debit, and to act as soon as a report arrives.

## What it changes

**Proven:** Zero liability can apply when the unauthorised transaction comes from the bank’s own fault, or from a third-party breach where the customer notifies the bank within three working days of receiving the bank’s communication. If the customer was negligent, for example by sharing payment credentials, the customer bears the loss until the transaction is reported. After that report, further loss is borne by the bank. For some third-party breaches reported in four to seven working days, the circular caps liability by account type.

**Plausible, not proven:** Faster reporting usually reduces the customer’s exposure. The exact outcome still depends on the facts and the bank’s published policy.

## What to do

Register for SMS alerts. If a debit looks wrong, notify the bank at once through its official channel and keep the complaint number. Do not share OTPs, PINs or passwords.

This is a reading of the RBI circular, not personal legal or financial advice.

## What we don't know

The 2017 circular is the primary text used here. Banks must also publish their own board-approved liability policy. Recheck both before relying on a figure.

## Evidence

- [RBI circular on customer liability in unauthorised electronic banking transactions, 6 July 2017](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NOTI1506072017.PDF)
""",
)
add(m, b)

m, b = story(
    id="s-family-scam-plan",
    canonical_slug="family-scam-response-plan-verify-before-you-pay",
    headline="Build a family scam-response plan before an urgent payment request arrives.",
    dek="Agree how you will verify a call, message or video before anyone transfers money. Official reporting starts with the bank and the national cyber-crime channels.",
    published_at_ist="2026-12-30T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="explainer",
    beat="life-trust",
    subbeat="family-safety",
    lens="caution",
    utility_flag=True,
    subject="Family verification plan for payment scams",
    original_source_urls=[
        "https://www.cybercrime.gov.in/",
        "https://sancharsaathi.gov.in/",
        "https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NOTI1506072017.PDF",
    ],
    source_type="official-primary",
    source_pubdate="2026-12-30",
    evidence_status="A",
    fact_claims=[
        "Sanchar Saathi tells victims of cyber-crime to report on helpline 1930 or cybercrime.gov.in.",
        "RBI asks customers to notify the bank of an unauthorised electronic transaction at the earliest.",
    ],
    why_it_matters="A convincing voice or video can rush a family into paying before anyone checks.",
    takeaway="Agree a family rule: no urgent transfer until a second person verifies the request on a known number.",
    who_benefits="Households that pause and verify.",
    who_bears_risk="People who share OTPs or pay because a message feels urgent.",
    what_is_unknown="No public page used here counts how many Indian families already have such a rule.",
    geography="India",
    seo_title="A family plan for payment scams | kunalai.in",
    seo_description="Agree how to verify urgent payment requests, then report suspected fraud to the bank and official cyber-crime channels.",
    evergreen=True,
    proof_stat="1930",
    proof_label="Cyber-crime helpline",
    proof_note="Sanchar Saathi lists 1930 and cybercrime.gov.in for reporting.",
    body="""## The signal

The National Cyber Crime Reporting Portal is the official site for reporting cyber crime in India. The Department of Telecommunications’ Sanchar Saathi site says a victim of cyber-crime should report on helpline 1930 or at cybercrime.gov.in. RBI’s 2017 directions tell customers to notify their bank of an unauthorised electronic transaction at the earliest.

## What it changes

**Proven:** Official reporting channels exist, and delay can raise the customer’s risk under RBI’s liability rules.

**Plausible, not proven:** A family rule will not stop every scam. It can slow the moment when someone is asked to pay in a hurry.

## What to do

Agree three steps: hang up, call back on a number you already have, and never share an OTP. If money has already moved, contact the bank immediately and report on 1930 or the official portal.

This is a safety checklist, not legal advice.

## What we don't know

Scam methods change. Recheck the official portal for the current reporting steps.

## Evidence

- [National Cyber Crime Reporting Portal](https://www.cybercrime.gov.in/)
- [Sanchar Saathi](https://sancharsaathi.gov.in/)
- [RBI customer-liability circular, 6 July 2017](https://www.rbi.org.in/commonman/Upload/English/Notification/PDFs/NOTI1506072017.PDF)
""",
)
add(m, b)

m, b = story(
    id="s-hai-2026-gap",
    canonical_slug="stanford-hai-2026-capability-preparedness-gap",
    headline="Stanford HAI’s 2026 AI Index says capability is racing ahead of our ability to manage it.",
    dek="The Index describes rapid gains in capability, investment and adoption, and slower progress in the frameworks used to govern and evaluate AI.",
    published_at_ist="2026-04-01T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="analysis",
    beat="life-trust",
    subbeat="governance",
    lens="caution",
    subject="Stanford HAI AI Index 2026",
    original_source_urls=["https://hai.stanford.edu/ai-index"],
    source_type="primary",
    source_pubdate="2026",
    evidence_status="B",
    fact_claims=[
        "Stanford HAI’s AI Index page says the 2026 report reveals a widening gap between what AI can do and how prepared institutions are to manage it.",
        "The same page says technical capabilities are improving, investment is accelerating and adoption is spreading, while governance frameworks lag.",
    ],
    why_it_matters="A tool can be widely used before a school, hospital or company has a rule for checking it.",
    takeaway="Before adopting a new AI tool at work, write down who checks the output and who is accountable if it is wrong.",
    who_benefits="Teams that pair adoption with a review step.",
    who_bears_risk="People who treat a capability demo as proof that the surrounding rules are ready.",
    what_is_unknown="The landing page summarises the report. Specific charts and methods sit inside the full Index and should be read before quoting a number.",
    geography="Global",
    seo_title="Stanford HAI 2026: capability versus preparedness | kunalai.in",
    seo_description="Stanford HAI’s 2026 AI Index describes a widening gap between what AI can do and how prepared institutions are to manage it.",
    evergreen=True,
    body="""## The signal

Stanford HAI’s AI Index page introduces the 2026 report. It says this year’s Index reveals a widening gap between what AI can do and how prepared we are to manage it. It also says technical capabilities are improving, investment is accelerating and adoption is spreading, while the frameworks needed to govern, evaluate and understand the technology are falling behind.

## What it changes

**Proven as HAI’s summary:** The Institute presents the Index as independent measurement. The landing page is a summary, not the full dataset.

**Plausible, not proven:** Faster adoption without review can raise the cost of mistakes in ordinary work.

## What to do

For one AI tool your team already uses, name the person who checks the output before it reaches a customer.

## What we don't know

This story does not quote a single Index chart. Read the report before using a precise figure in a decision.

## Evidence

- [Stanford HAI: AI Index](https://hai.stanford.edu/ai-index)
""",
)
add(m, b)

m, b = story(
    id="s-indiaai-safe-trusted",
    canonical_slug="indiaai-safe-and-trusted-ai-projects",
    headline="India’s IndiaAI mission is funding Safe and Trusted AI projects. Outcomes still need checking.",
    dek="A PIB note dated 27 July 2026 says the Safe and Trusted AI pillar includes 13 responsible AI projects, alongside compute, labs and centres of excellence.",
    published_at_ist="2026-07-27T16:42:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="signal",
    beat="life-trust",
    subbeat="india-policy",
    lens="opportunity",
    subject="IndiaAI Safe and Trusted AI pillar",
    original_source_urls=["https://www.pib.gov.in/PressReleasePage.aspx?PRID=2289946&lang=1&reg=3"],
    source_type="official-primary",
    source_pubdate="2026-07-27",
    evidence_status="B",
    fact_claims=[
        "PIB says the Government approved the IndiaAI Mission in March 2024 with an outlay of ₹10,371 crore over five years.",
        "The 27 July 2026 release says 13 Responsible AI Projects, 58 AI Centres of Excellence and 27 India Data and AI Labs strengthen the Safe and Trusted AI pillar.",
    ],
    why_it_matters="A public AI programme can change who gets compute, skills and safety tools. A project count is not the same as a proven public benefit.",
    takeaway="If a scheme claims to help your college, startup or workplace, look for the project name, the deliverable and an independent result.",
    who_benefits="Institutions that can use public compute, labs or safety research.",
    who_bears_risk="Citizens who treat a project count as proof that harms are already solved.",
    what_is_unknown="The PIB note lists programme counts. It does not independently evaluate each project’s outcome.",
    geography="India",
    seo_title="IndiaAI Safe and Trusted AI projects | kunalai.in",
    seo_description="PIB says IndiaAI’s Safe and Trusted AI pillar includes 13 responsible AI projects. Programme outcomes still need independent checking.",
    body="""## The signal

On 27 July 2026 the Press Information Bureau published a note from the Ministry of Electronics and IT on the Safe and Trusted AI pillar of the IndiaAI Mission. It says the Government approved the Mission in March 2024 with an outlay of ₹10,371 crore over five years. It lists 13 Responsible AI Projects, 58 AI Centres of Excellence and 27 India Data and AI Labs under that pillar.

## What it changes

**Proven as a government statement:** PIB is the official source for these programme counts. The blueprint for this site treats official lab and government sources as interested parties.

**Plausible, not proven:** Public compute and safety research can widen access. The release does not show that every listed project has delivered a measured public benefit.

## What to do

If a local institution says it is part of IndiaAI, ask for the project name and what a student, worker or citizen can use today.

## What we don't know

Independent evaluations of the 13 responsible AI projects are not in this PIB note. Recheck later releases before treating a count as an outcome.

## Evidence

- [PIB: Safe and Trusted AI pillar under IndiaAI Mission, 27 July 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2289946&lang=1&reg=3)
""",
)
add(m, b)

m, b = story(
    id="s-msft-wti-2026",
    canonical_slug="microsoft-work-trend-index-2026-human-agency",
    headline="Microsoft’s 2026 Work Trend Index asks whether organisations can use the agency AI leaves behind.",
    dek="The 5 May 2026 annual report is titled around agents, human agency and the opportunity for every organisation. It is vendor research and should be read that way.",
    published_at_ist="2026-05-05T09:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="analysis",
    beat="work-money",
    subbeat="workplace",
    lens="opportunity",
    subject="Microsoft Work Trend Index 2026",
    original_source_urls=["https://www.microsoft.com/en-us/worklab/work-trend-index"],
    source_type="company-research",
    source_pubdate="2026-05-05",
    evidence_status="B",
    fact_claims=[
        "Microsoft’s Work Trend Index page lists an annual report dated 5 May 2026 titled Agents, human agency, and the opportunity for every organization.",
        "The page describes the Index as global surveys and observational studies on how work is changing.",
    ],
    why_it_matters="If agents take on more execution, the remaining human work is judgement, review and responsibility.",
    takeaway="Pick one workflow and write which steps an agent may draft, and which decision a named person still owns.",
    who_benefits="Teams that redesign the review step instead of only adding a tool.",
    who_bears_risk="Workers whose employers treat vendor research as an independent census.",
    what_is_unknown="This story does not repeat unpublished survey percentages. Microsoft is an interested party.",
    geography="Global",
    seo_title="Microsoft Work Trend Index 2026 and human agency | kunalai.in",
    seo_description="Microsoft’s 5 May 2026 Work Trend Index focuses on agents and human agency. It is vendor-funded research.",
    body="""## The signal

Microsoft’s Work Trend Index page lists the 5 May 2026 annual report *Agents, human agency, and the opportunity for every organization*. The page says that as AI and agents take on execution, human agency expands, and asks whether organisations are built to capture it.

## What it changes

**Proven:** Microsoft published that report on that date. The Work Trend Index is Microsoft’s own research programme.

**Plausible, not proven:** If execution gets cheaper, the scarce skill may be deciding what should be done and checking the result. That is a management question, not a finding that every firm has already made the shift.

## What to do

Use The Human Line by Kunal Mukherjee on one live task: what AI should do, what a person should do, and where they work together.

## What we don't know

Vendor research can be useful and still incomplete. Independent workplace evidence should sit beside it before a company changes roles.

## Evidence

- [Microsoft Work Trend Index](https://www.microsoft.com/en-us/worklab/work-trend-index)
""",
)
add(m, b)

m, b = story(
    id="s-deepmind-safeguards-signal",
    canonical_slug="deepmind-gemini-cryptanalysis-safeguards",
    headline="DeepMind is limiting Gemini’s use for breaking widely used cryptography.",
    dek="The 27 December 2026 note describes new safeguards on Gemini Carbon and Neon, and a clearer ban on using the models to weaken widely used encryption.",
    published_at_ist="2026-12-27T10:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="signal",
    beat="life-trust",
    subbeat="security",
    lens="caution",
    subject="DeepMind Gemini cryptanalysis safeguards",
    original_source_urls=[
        "https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/",
        "https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/",
    ],
    source_type="primary+independent",
    source_pubdate="2026-12-27",
    corroboration=["https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/"],
    evidence_status="A",
    fact_claims=[
        "DeepMind said it started rolling out safeguards on Gemini Carbon and Neon to prevent use for breaking widely used cryptographic schemes.",
        "DeepMind said defenders can still use Gemini to move code to post-quantum cryptography and to do defensive security work.",
    ],
    why_it_matters="A model that can help defenders can also be asked to weaken the locks those defenders rely on.",
    takeaway="If your team uses Gemini for security work, check which requests are now refused and keep defensive tasks on an approved path.",
    who_benefits="Defenders who still need help with post-quantum migration and security reviews.",
    who_bears_risk="Anyone who treats a model refusal as proof that cryptography is already broken.",
    what_is_unknown="DeepMind says the guardrails should affect a limited number of specific requests, and that false refusals can still happen.",
    geography="Global",
    seo_title="DeepMind Gemini cryptanalysis safeguards | kunalai.in",
    seo_description="DeepMind says Gemini Carbon and Neon now have safeguards against breaking widely used cryptography.",
    body="""## The signal

On 27 December 2026 Google DeepMind published *Dedicated cryptanalysis safeguards for Gemini*. It said recent progress in cryptanalysis, including AI-assisted work, had raised the risk of breaking widely used cryptography. It pointed to a 2 December advisory from the NSA, CISA and the Office of the National Cyber Director urging faster migration to post-quantum encryption. DeepMind said it had started rolling out safeguards on Gemini Carbon and Neon.

## What it changes

**Proven:** The company described the policy update and the safeguard rollout. TechCrunch independently reported that Google was adding guardrails to prevent Gemini from weakening cryptography. DeepMind said defenders can still use Gemini to port code to post-quantum cryptography and to do security reviews.

**Plausible, not proven:** Stronger refusals can reduce one misuse path. They do not prove that current systems have been broken.

## What to do

If you work in security or software, read the DeepMind note for what remains allowed, and keep a human review on any cryptographic change.

## What we don't know

DeepMind acknowledges that dual-use guardrails can cause unnecessary refusals. The note does not claim that a particular bank or website has been compromised.

## Evidence

- [DeepMind: Dedicated cryptanalysis safeguards for Gemini, 27 December 2026](https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/)
- [TechCrunch, 27 December 2026](https://techcrunch.com/2026/12/27/google-says-its-adding-guardrails-to-prevent-gemini-from-weakening-cryptography/)
""",
)
add(m, b)

m, b = story(
    id="s-sbi-dicgc-list",
    canonical_slug="state-bank-of-india-on-dicgc-insured-list",
    headline="State Bank of India is on DICGC’s insured-bank list. The ₹5 lakh limit still applies once, not once per branch.",
    dek="DICGC’s insured-bank list, updated 21 December 2026, includes State Bank Of India. Cover is counted per depositor, per bank, in the same right and capacity.",
    published_at_ist="2026-12-21T11:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="explainer",
    beat="work-money",
    subbeat="deposit-insurance",
    lens="caution",
    subject="SBI and DICGC insurance",
    original_source_urls=[
        "https://www.dicgc.org.in/insured-banks",
        "https://dicgc.org.in/guide-to-deposit-insurance",
    ],
    source_type="official-primary",
    source_pubdate="2026-12-21",
    evidence_status="A",
    fact_claims=[
        "The DICGC insured-bank list updated as on 21 December 2026 includes State Bank Of India.",
        "DICGC aggregates deposits across branches of the same bank.",
    ],
    why_it_matters="A large bank’s branch network can make the cover look larger than it is.",
    takeaway="If you bank with SBI, add deposits held in the same right and capacity across branches before you assume you are fully covered.",
    who_benefits="SBI depositors who check the official list and the aggregation rule.",
    who_bears_risk="People who count each branch as a separate ₹5 lakh limit.",
    what_is_unknown="Being on the insured list is not a statement about any cyber incident.",
    geography="India",
    seo_title="SBI on the DICGC insured-bank list | kunalai.in",
    seo_description="State Bank Of India appears on DICGC’s insured-bank list updated 21 December 2026. Branch deposits are aggregated.",
    evergreen=True,
    body="""## The signal

DICGC’s list of insured banks, updated as on 21 December 2026, includes the entry State Bank Of India. The deposit-insurance guide says deposits kept in different branches of a bank are aggregated, and a maximum of up to ₹5 lakh is paid.

## What it changes

**Proven:** SBI is on the current insured list. Multiple SBI branches do not create multiple ₹5 lakh limits for the same depositor in the same right and capacity.

**Plausible, not proven:** Customers may still hold deposits at other insured banks, which DICGC assesses separately.

## What to do

Confirm the bank name on the current DICGC list, then add your SBI deposits in the same right and capacity.

This is public DICGC information, not personal financial advice.

## What we don't know

The list can change. Recheck the DICGC page before relying on it.

## Evidence

- [DICGC: List of insured banks, updated 21 December 2026](https://www.dicgc.org.in/insured-banks)
- [DICGC: A guide to deposit insurance](https://dicgc.org.in/guide-to-deposit-insurance)
""",
)
add(m, b)

m, b = story(
    id="s-iab-disclosure",
    canonical_slug="younger-consumers-want-ai-ads-disclosed",
    headline="Younger consumers want AI images and video disclosed. Fewer than half of advertisers always do it.",
    dek="IAB’s 2026 study says more than half of consumer respondents want disclosure when an ad is fully AI-generated or uses AI video or images.",
    published_at_ist="2026-01-15T11:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="signal",
    beat="brands-business",
    subbeat="advertising",
    lens="opportunity",
    subject="IAB disclosure findings",
    original_source_urls=["https://www.iab.com/insights/the-ai-gap-widens/"],
    source_type="primary",
    source_pubdate="2026-01-15",
    evidence_status="A",
    fact_claims=[
        "IAB says more than half of consumer respondents want advertisers to disclose if an ad is 100% AI-generated, uses AI video, or has AI images.",
        "IAB says 89% of advertisers who have used generative AI to create ads at least sometimes disclose, and fewer than half always do.",
    ],
    why_it_matters="Disclosure is a practical brand choice, not only a legal debate.",
    takeaway="If an ad uses AI images or video, say so in plain language and watch whether trust holds.",
    who_benefits="Brands that disclose clearly.",
    who_bears_risk="Advertisers who assume silence is safer.",
    what_is_unknown="The study does not measure every Indian platform’s disclosure rule.",
    geography="United States sample",
    seo_title="IAB: younger consumers want AI ads disclosed | kunalai.in",
    seo_description="IAB found younger consumers want AI images and video disclosed, while fewer than half of advertisers always disclose.",
    evergreen=True,
    body="""## The signal

IAB’s 15 January 2026 report says more than half of consumer respondents want advertisers to disclose if an ad is 100% AI-generated, if it uses AI video, or if it has AI images. Nearly half want disclosure of AI voices or AI avatars. The same report says 89% of advertisers who have used generative AI to create ads at least sometimes disclose, but fewer than half always do.

## What it changes

**Proven:** In this IAB sample, disclosure is a stated consumer preference, and consistent advertiser practice is incomplete.

**Plausible, not proven:** Clear disclosure can support trust. It does not fix a weak product.

## What to do

Add one line to the next AI-assisted ad that says what was generated, then ask customers whether the line helped.

## What we don't know

Platform rules and Indian advertising standards may add duties beyond this survey. Check the rule that applies to the campaign.

## Evidence

- [IAB: The AI Ad Gap Widens, 15 January 2026](https://www.iab.com/insights/the-ai-gap-widens/)
""",
)
add(m, b)

m, b = story(
    id="s-ilo-jobs-transformed",
    canonical_slug="ilo-most-jobs-transformed-rather-than-made-redundant",
    headline="The ILO’s 2025 jobs update expects transformation more often than wholesale redundancy.",
    dek="Because many tasks still need human input, the ILO says most jobs with generative AI exposure are more likely to change than to disappear.",
    published_at_ist="2025-05-20T11:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="signal",
    beat="work-money",
    subbeat="jobs",
    lens="opportunity",
    subject="ILO transformation versus redundancy",
    original_source_urls=["https://www.ilo.org/publications/generative-ai-and-jobs-2025-update"],
    source_type="primary",
    source_pubdate="2025-05-20",
    evidence_status="A",
    fact_claims=[
        "The ILO 2025 brief says most jobs will be transformed rather than made redundant because of the continued need for human input.",
    ],
    why_it_matters="A transformation story asks what skill to build. A redundancy story can freeze people in place.",
    takeaway="Name one task in your job that is changing, and one skill that would let you supervise the new version of that task.",
    who_benefits="Workers who can show they can check and improve AI output.",
    who_bears_risk="People who wait for a single national forecast before they adapt.",
    what_is_unknown="Transformation is not painless. Some routine roles can still shrink.",
    geography="Global",
    seo_title="ILO: jobs more likely to be transformed than made redundant | kunalai.in",
    seo_description="The ILO’s 2025 update says most jobs with generative AI exposure are more likely to be transformed than made redundant.",
    evergreen=True,
    body="""## The signal

The ILO’s 20 May 2025 brief says that because of the continued need for human input, most jobs will be transformed rather than made redundant. It also calls for the transition to be managed through social dialogue.

## What it changes

**Proven:** That is the ILO’s published conclusion from its 2025 exposure update.

**Plausible, not proven:** A transformed job can still lose routine tasks, pay or entry-level openings. The brief does not promise that every worker gains.

## What to do

Ask your manager which tasks in your role are being redesigned this quarter, and what proof of judgement the new version will need.

## What we don't know

The brief is global. It does not replace local hiring data.

## Evidence

- [ILO: Generative AI and jobs, 20 May 2025](https://www.ilo.org/publications/generative-ai-and-jobs-2025-update)
""",
)
add(m, b)

m, b = story(
    id="s-kantar-consumer-research",
    canonical_slug="only-32-percent-use-ai-assistants-to-research-brands",
    headline="Most consumers already use AI assistants. Only 32% use them to research brands.",
    dek="Kantar’s 2026 Media Reactions study separates everyday AI use from brand research, and finds trust in AI recommendations even lower.",
    published_at_ist="2026-10-02T11:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="signal",
    beat="brands-business",
    subbeat="search-discovery",
    lens="opportunity",
    subject="Kantar consumer use of AI assistants",
    original_source_urls=["https://www.kantar.com/press-center/net-75-percent-of-marketers-plan-to-increase-investment-in-ai-visibility"],
    source_type="primary",
    source_pubdate="2026-10-02",
    evidence_status="B",
    fact_claims=[
        "Kantar says most people already use AI assistants.",
        "Kantar says only 32% of consumers are using them to research brands and products.",
        "Kantar says only 23% trust their recommendations.",
    ],
    why_it_matters="A brand can overestimate how many shoppers start with an AI assistant.",
    takeaway="Keep the pages and reviews a careful shopper still checks, and test what an assistant says about you.",
    who_benefits="Brands that stay accurate in both search and AI answers.",
    who_bears_risk="Teams that move budget on marketer expectation alone.",
    what_is_unknown="Kantar’s release does not break the 32% figure down by country on this page.",
    geography="Global study",
    seo_title="Only 32% use AI assistants to research brands, Kantar says | kunalai.in",
    seo_description="Kantar’s 2026 study says 32% of consumers use AI assistants to research brands and 23% trust the recommendations.",
    body="""## The signal

Kantar’s 2 October 2026 release says the majority of people feel positive about generative AI’s possibilities and most already use AI assistants. It also says only 32% of consumers are using them to research brands and products, and only 23% trust their recommendations.

## What it changes

**Proven as a Kantar finding:** Everyday use of assistants is not the same as brand research, and trust is lower still.

**Plausible, not proven:** Brands that abandon ordinary product pages too early may lose the shoppers who still check them.

## What to do

Search for your brand in one assistant and on the open web. Note any mismatch a customer would see.

## What we don't know

The release does not say how the 32% varies by age or country.

## Evidence

- [Kantar Media Reactions 2026 release, 2 October 2026](https://www.kantar.com/press-center/net-75-percent-of-marketers-plan-to-increase-investment-in-ai-visibility)
""",
)
add(m, b)

m, b = story(
    id="s-dicgc-different-banks",
    canonical_slug="deposits-in-different-banks-are-insured-separately",
    headline="Deposits in different banks are insured separately. The ₹5 lakh limit is not a household cap.",
    dek="DICGC says coverage is applied separately to deposits in each insured bank, even if two banks close on the same day.",
    published_at_ist="2026-12-21T12:00:00+05:30",
    updated_at="2026-12-30T07:30:00+05:30",
    type="explainer",
    beat="work-money",
    subbeat="deposit-insurance",
    lens="opportunity",
    subject="DICGC separate cover across banks",
    original_source_urls=["https://dicgc.org.in/guide-to-deposit-insurance"],
    source_type="official-primary",
    source_pubdate="2026-12-21",
    evidence_status="A",
    fact_claims=[
        "DICGC says if you have deposits with more than one bank, the coverage limit is applied separately to the deposits in each bank.",
        "DICGC says funds at two banks closed on the same day would be insured separately.",
    ],
    why_it_matters="The aggregation rule is often remembered without the separate-bank rule.",
    takeaway="List each insured bank you use, then apply the ₹5 lakh same-right-and-capacity test inside each bank.",
    who_benefits="Depositors who understand both the branch rule and the multi-bank rule.",
    who_bears_risk="People who treat ₹5 lakh as a limit on all their savings everywhere.",
    what_is_unknown="This is not advice to split money across banks. Other risks, rates and access still matter.",
    geography="India",
    seo_title="DICGC cover is separate at each insured bank | kunalai.in",
    seo_description="DICGC applies the deposit-insurance limit separately at each insured bank.",
    evergreen=True,
    body="""## The signal

DICGC’s guide says that if you have deposits with more than one bank, deposit insurance coverage is applied separately to the deposits in each bank. If two banks close on the same day, funds from each bank are insured separately.

## What it changes

**Proven:** The ₹5 lakh limit is per depositor, per insured bank, in the same right and capacity. It is not a single cap on every rupee a household holds.

**Plausible, not proven:** Spreading deposits can change cover. It can also change convenience, rates and fraud exposure. Those trade-offs are personal.

## What to do

Make a simple list: bank name, whether it is on the DICGC list, and the total held there in the same right and capacity.

This is public information, not personal financial advice.

## What we don't know

The guide does not tell any one person how to arrange their savings.

## Evidence

- [DICGC: A guide to deposit insurance](https://dicgc.org.in/guide-to-deposit-insurance)
""",
)
add(m, b)


def main():
    STORIES.mkdir(parents=True, exist_ok=True)
    for meta, body in STORIES_DATA:
        path = STORIES / f"{meta['canonical_slug']}.md"
        path.write_text(dump_story(meta, body), encoding="utf-8")
        print("wrote", path.name)
    print(f"{len(STORIES_DATA)} stories")


if __name__ == "__main__":
    main()
