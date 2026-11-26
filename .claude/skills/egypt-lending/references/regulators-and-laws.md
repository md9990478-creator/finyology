# Regulators, laws, and infrastructure

Snapshot 2026-11-26. Source keys refer to `sources.md`. Labels are defined in `SKILL.md`.

## Who regulates what

| Area | Regulator | Main law (official Arabic title) | Notes | Label / source |
|---|---|---|---|---|
| Banks: deposits, loans, cards, bank-issued mobile wallets | Central Bank of Egypt (CBE) | Law No. 194 of 2020, قانون البنك المركزي والجهاز المصرفي | Replaced Law No. 88 of 2003. Published 15 Sep 2020. Also covers **credit bureaus**, payment system operators, and payment service providers. Min. bank capital EGP 5bn (Art. 64). | Search summary (S1, S2); ChatGPT-cited (C1) |
| Consumer finance by non-banks (instalment sales, BNPL) | Financial Regulatory Authority (FRA) | Law No. 18 of 2020, قانون تنظيم نشاط التمويل الاستهلاكي | Consumer finance by banks is outside this law. Every provider needs an FRA licence. | Search summary (S3); title recited in the Gazette text of Decision 2863 (Read: official, S25) |
| Microfinance and MSME finance (companies, associations, NGOs) | FRA | Law No. 141 of 2014, قانون تنظيم نشاط التمويل متناهي الصغر, expanded by Law No. 201 of 2020 to MSME finance | Only entities listed in Art. 3 may practise microfinance. | Search summary (S4); ChatGPT-cited |
| Non-bank fintech | FRA | Law No. 5 of 2022, قانون تنظيم وتنمية استخدام التكنولوجيا المالية في الأنشطة المالية غير المصرفية | Signed 14 Feb 2022. Sandbox, temporary licences, consumer protection. FRA decrees 139-141 of 2023. | Search summary (S5); title recited in Decision 2863 (Read: official, S25) |
| FRA itself | FRA | Law No. 10 of 2009 on supervising non-bank financial markets and instruments | Cited as the legal basis of FRA decisions. | Read: official (S25) |
| Personal data outside the CBE perimeter | Personal Data Protection Center (PDPC) | Law No. 151 of 2020 + Ministerial Decision 816 of 2025 | Banks are exempt; see `data-protection.md`. | See that file |

**Rule of thumb:** a bank answers to the CBE, and consumer finance or microfinance answers to the FRA. When a bank and a fintech co-brand a product, identify the actual lending entity. Under Law 194/2020 Art. 205, CBE approval is needed for digital finance bundled with payment and collection services, whatever the provider's legal form. (Read: secondary, S7)

## Regulatory sandboxes

| Sandbox | Scope | What we know | Label / source |
|---|---|---|---|
| **CBE regulatory sandbox** | Banking and payments fintech | Cohort-based. Cohort 1: eKYC for mobile-wallet onboarding (Jul 2019). Cohort 2: open theme (Nov 2020). Cohort 3: lending-based crowdfunding (Jul 2023). Registered fintechs and licensed institutions, **including banks**, can apply, with priority to fintechs backed by a financial institution. No admitted no-file alternative-scoring project and no open Nov 2026 intake found. | ChatGPT-cited, CBE pages (C2) |
| **FRA-Sandbox** (portal frasandbox.com) | Non-bank financial services | On 5 Nov 2026 the FRA gave preliminary approval to **WeLend with Tamweely**: AI credit assessment from SME financial and operating data, with human oversight. 11 preliminary approvals and 2 projects in live testing in total. First live testing announced 8 Aug 2026. | ChatGPT-cited, FRA (C3); Search summary (S9) |

For FinYology: a bank-led pilot would go to the **CBE** sandbox, with the bank as applicant or sponsor. Admission, a live test, and general rollout are separate milestones.

## eKYC and digital onboarding

- **CBE circular, 23 Aug 2026**: كتاب دوري بشأن القواعد المنظمة لخدمات منظومة الهوية المالية الرقمية للتعرف على عملاء البنوك والتحقق من هوياتهم إلكترونياً (Digital Financial Identity). It gives one digital identity per retail customer and supports remote identification and account opening. It is an onboarding framework, not a right to share underwriting data. (ChatGPT-cited, CBE (C4); Search summary S12)
- **FRA:** digital identity and data verification under FRA Board Decisions 140 of 2023 and 186 of 2024 (amended by 133 of 2026). (Read: official, S25)
- **Digital banks:** CBE licensing rules issued July 2023. (Search summary, S14)

## Payments and open-banking infrastructure

- **Mobile wallets are issued by banks.** Telecoms brand and distribute them. CBE directory examples: Vodafone Cash with ALEXBANK, WE Pay with Banque Misr, Orange Cash with NBE. When requesting wallet data, distinguish the issuing bank, the telecom, and the payment service provider. (ChatGPT-cited, CBE (C5))
- **Instant Payment Network (IPN/InstaPay):** governed by a CBE circular of 26 Oct 2021. (ChatGPT-cited, CBE (C5))
- **PSO/PSP licensing rules (CBE, 19 Jun 2025)** cover **payment initiation and account information services**. No universal open-finance API for credit underwriting was found, and no right to pull external payment histories just because the applicant consented. (ChatGPT-cited, CBE (C5))
