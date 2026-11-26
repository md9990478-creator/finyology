# Personal data, banking secrecy, and outsourcing

Snapshot 2026-11-26. Source keys refer to `sources.md`. Labels are defined in `SKILL.md`.

## The PDPL and its regulations

- **Law No. 151 of 2020**, قانون رقم 151 لسنة 2020 بإصدار قانون حماية البيانات الشخصية, published 15 Jul 2020. (ChatGPT-cited, C11)
- **Executive regulations:** قرار وزير الاتصالات وتكنولوجيا المعلومات رقم 816 لسنة 2025 بإصدار اللائحة التنفيذية لقانون حماية البيانات الشخصية, published in الوقائع المصرية on **1 Nov 2025** and effective **2 Nov 2025**. One Chambers article says "81"; the gazetted heading says 816. (ChatGPT-cited, C11; the gazette copy we fetched was scanned images)
- **Compliance window:** issuing Art. 6 gives one year from the regulations. Baker McKenzie gives 31 Oct 2026; others say 1 Nov 2026. Either way it **has expired**. The PDPC runs an online application portal. No public enforcement order or fine found yet. (ChatGPT-cited, C11; Read: secondary, S11)

## The bank exemption

- **Issuing Art. 3(6)** excludes البيانات الشخصية لدى البنك المركزي المصري والجهات الخاضعة لرقابته وإشرافه, **except money-transfer and exchange companies**. For those two, the CBE's rules on handling personal data apply. (ChatGPT-cited, Gazette, C11; existence confirmed by Read: secondary, S11)
- The exemption is about **who holds the data**. It does not cover a university, a software vendor, or a telecom's own customer database. Assess each party separately. (ChatGPT-cited, C11)
- **Banking secrecy, Law 194/2020** (ChatGPT-cited, C12):
  - Art. 140: customer data, accounts, and transactions are confidential; disclosure needs written permission or a judicial route.
  - Arts. 142-143: onward disclosure and exceptions, including regulated **credit reporting** and data needed for **outsourced services**.
  - Art. 96: the CBE sets which technical and outsourced services are important, and provider conditions.
- **Bank customer-protection instructions (2019):** use or sharing of customer data needs approval, subject to law, and security at both the bank and the third party. (ChatGPT-cited, C8)
- **Cloud and outsourcing:** law-firm guidance covers outsourcing contract terms (confidentiality, continuity, termination). No universal permission was found for hosting identifiable loan applications in a foreign cloud. For a real pilot, the bank approves hosting, data flows, purpose, access, and retention before any customer data is connected. (ChatGPT-cited, C12)

## What the PDPL requires of the entities it covers

This applies, for example, to a telecom or utility that shares its customers' data. (Read: secondary, S11, unless marked)

- Processing needs a legal basis, such as valid consent or a contract.
- Consent must be explicit and granular. It is **invalid if access to a service depends on it**.
- **Sensitive data includes financial data** and needs explicit written consent. Non-bank controllers reportedly need a PDPC licence to process it. (licence: Search summary, S10)
- Transfers abroad need a PDPC licence or permit. (Search summary, S10)
- Breaches are reported to the PDPC within 72 hours. Privacy notices must be in Arabic. Fines are reported at EGP 200,000 to 5 million.

## What this means for FinYology's design

| Data | Held by | Rules | Our design |
|---|---|---|---|
| Application form, bank account history (stage 1) | The bank | Banking secrecy (Law 194/2020) and CBE rules; PDPL exempt | Credit assessment only; access logged in the audit trail |
| Mobile-wallet data | The **issuing bank** (telecoms only brand and distribute) | Banking secrecy and CBE rules at the issuing bank | Consent plus an agreement with the issuing bank if it is not our bank |
| Telecom and utility payments (stage 2) | Non-bank companies | PDPL applies at the source: explicit consent; financial data is sensitive | Explicit, recorded consent; refusing never blocks the application; a named provider and interface, because consent alone is not a data feed |
| Any processing abroad (e.g. a foreign cloud) | - | PDPC licence (non-bank) or bank approval (bank data) | Demo runs locally; real pilot hosting approved by the bank |

Safe slide wording: "Alternative data is used only with the customer's explicit, recorded consent, in line with banking secrecy and CBE rules for bank-held data, and the Personal Data Protection Law for third-party providers."
