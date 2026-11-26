# Personal data protection

Snapshot 2026-11-26. Source keys refer to `sources.md`. None of this was checked against the official Arabic text of the law.

## The law and its regulations

- **Law No. 151 of 2020** on the Protection of Personal Data (PDPL). (S10, S11)
- **Executive regulations:** Ministerial Decision No. 816 of 2025 from the Ministry of Communications and IT, issued around 1 Nov 2025. One source cites Decision No. 81 of 2025, and another says a Prime Ministerial decree. *Verify the number in the Gazette.* (S10, search summary; S11, read)
- **Compliance deadline:** a one-year grace period ended around 31 Oct / 1 Nov 2026, so **enforcement has started**. (S10, S11)
- **Supervisor:** the Personal Data Protection Center (PDPC), whose inspectors hold judicial authority. (S11, read)

## The bank exemption (most important for us)

- Article 3: the law **does not apply to personal data held by the Central Bank of Egypt and entities under its supervision**, except money-transfer companies and currency-exchange companies. The CBE's own rules on handling personal data apply to them instead. (S11, read; also PwC and Baker McKenzie in search summaries)
- Law 194/2020 separately requires licensed institutions to keep secure systems that protect the confidentiality of customer data and accounts. (S10, search summary)
- Consequence: for a **bank**, data governance comes from CBE rules and banking confidentiality, not the PDPL. Do not present PDPL obligations as applying to banks in the same way. (S11, read)

## What the PDPL requires of the entities it covers

These apply, for example, to a telecom or utility company that shares data about its customers. (S11, read, unless marked)

- Processing needs a legal basis, such as valid consent or performing a contract.
- Consent must be explicit and granular. It is **invalid if access to a service is made conditional on it**.
- **Sensitive data includes financial data**, along with health, biometric, religious, and children's data. It needs explicit written consent. Another commentary adds that non-bank controllers need a PDPC licence before processing sensitive data. (S10, search summary)
- Transfers of personal data outside Egypt need a separate licence or permit from the PDPC (Art. 16 of the regulations). (S10, search summary)
- Breaches must be reported to the PDPC within 72 hours, then to affected individuals within three business days.
- Privacy notices must be concise, visible, and in Arabic.
- Fines reported range from EGP 200,000 to EGP 5 million.

## What this means for FinYology's design

| Data in our platform | Who holds it | Rules that apply | What our design does |
|---|---|---|---|
| Application form, bank account history (rollout stage 1) | The bank | CBE data rules + banking confidentiality (PDPL exempt) | Use only for credit assessment; log access in the audit trail |
| Mobile-wallet data | Wallets are bank-issued, so likely the bank or its partner (*verify per wallet*) | Likely CBE rules | Consent checkbox before use |
| Telecom and utility bill payments (rollout stage 2) | Non-bank companies | PDPL applies to the source: explicit consent; financial data is sensitive | Explicit, recorded consent; the decision never depends on agreeing to share (consent is not a condition of service) |
| Any data sent abroad (e.g. cloud hosting) | - | PDPC licence for transfers outside Egypt | Demo runs locally; no cloud processing of personal data |

Safe slide wording: "Alternative data is used only with the customer's explicit, recorded consent, in line with CBE data rules for banks and the Personal Data Protection Law for third-party data providers." Avoid saying "PDPL-compliant bank" or naming articles until verified.
