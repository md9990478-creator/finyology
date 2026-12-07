# Agent Watch data dictionary

The tables a bank fills so that Agent Watch can run on its own data. The synthetic demo data uses exactly the same tables. Empty templates are in [data-template/](data-template/). Generated from `src/agentwatch/schema.py`: change the schema there, then run `python -m src.agentwatch.schema`.

Dates are `YYYY-MM-DD`, date-times `YYYY-MM-DD HH:MM`, lists use `;`, and true/false are written `true` and `false`.

## `agents`

One row per banking agent (the legal entity the bank contracts with).

| Column | Type | Meaning | Allowed values or example |
|---|---|---|---|
| `agent_id` | text | The bank's ID for the agent. | e.g. `AG-001` |
| `agent_name` | text | The agent's name. | e.g. `DEMO Post Office 001` |
| `agent_type` | text | Kind of agent. | `post_office`, `payment_outlet`, `mobile_shop` |
| `approval_date` | date | Date of the CBE's written approval of the contract (clause 8-2). | e.g. `2026-12-15` |
| `contract_end` | date | End of the contract: at most three years after it starts (clause 10). | e.g. `2029-12-14` |
| `allowed_products` | text | Products the bank allows this agent to handle (clause 7-4), separated by ';'. | `inclusion_account`, `wallet`, `standard_account`, `card_delivery`, `loan_application` |

## `outlets`

One row per outlet (a place where an agent serves customers).

| Column | Type | Meaning | Allowed values or example |
|---|---|---|---|
| `outlet_id` | text | The bank's ID for the outlet. | e.g. `OUT-001-1` |
| `agent_id` | text | The agent that runs the outlet. | e.g. `AG-001` |
| `governorate` | text | Governorate of the outlet (two-digit code). | e.g. `24` |
| `area_type` | text | Urban or rural area. | `urban`, `rural` |
| `is_mobile_unit` | bool | A mobile unit named in the contract (clause 10-10). | `true`, `false` |
| `open_days` | text | Days the contract allows service (clause 10-16), separated by ';'. | `Mon`, `Tue`, `Wed`, `Thu`, `Fri`, `Sat`, `Sun` |
| `open_time` | text | Opening time in the contract (24-hour clock). | e.g. `08:00` |
| `close_time` | text | Closing time in the contract (24-hour clock). | e.g. `15:00` |

## `files`

One row per customer file an agent sends to the bank.

| Column | Type | Meaning | Allowed values or example |
|---|---|---|---|
| `file_id` | text | The bank's ID for the file. | e.g. `F-000123` |
| `agent_id` | text | Agent that sent the file. | e.g. `AG-001` |
| `outlet_id` | text | Outlet where the file was taken. | e.g. `OUT-001-1` |
| `submitted_at` | datetime | When the agent submitted the file. | e.g. `2027-02-14 10:35` |
| `product` | text | What the customer applied for. | `inclusion_account`, `wallet`, `standard_account`, `card_delivery`, `loan_application` |
| `customer_id` | text | The bank's ID for the customer. | e.g. `C-000123` |
| `customer_name` | text | Customer's name. Synthetic data uses tokens. | e.g. `DEMO-PERSON-00123` |
| `family_name` | text | Customer's family name, used to tell households apart. Synthetic data uses tokens. | e.g. `FAM-0456` |
| `national_id` | text | 14-digit national ID number. Never shown in full on screen. | e.g. `29504152401234` |
| `birth_date` | date | Date of birth written in the file. | e.g. `1995-04-15` |
| `gender` | text | Gender written in the file. | `F`, `M` |
| `phone` | text | Customer's mobile number. Synthetic data uses non-dialable tokens. | e.g. `PH-0012345` |
| `address_id` | text | Customer's address, as an ID. Synthetic data uses tokens. | e.g. `ADDR-004567` |
| `presented_by` | text | Who dealt with the agent. Only the account holder is allowed (clauses 6-2-4, 10-20). | `account_holder`, `proxy` |

## `verifications`

How each file's identity check was done.

| Column | Type | Meaning | Allowed values or example |
|---|---|---|---|
| `file_id` | text | The file. | e.g. `F-000123` |
| `route` | text | In person at the agent (4-1), through the Digital Financial Identity system at the agent (4-2), or sent to the agent after electronic verification failed. | `agent_in_person`, `haweya_at_agent`, `referred_from_haweya` |
| `result` | text | Result of the identity check. | `verified`, `failed` |
| `verified_at` | datetime | When the check was done. | e.g. `2027-02-14 10:41` |

## `documents`

One row per document a file needs.

| Column | Type | Meaning | Allowed values or example |
|---|---|---|---|
| `file_id` | text | The file. | e.g. `F-000123` |
| `doc_type` | text | Kind of document. | `national_id_copy`, `address_proof`, `income_proof` |
| `received_at` | date | Date the bank received it from the agent. Empty if not received (clause 10-11 sets 30 working days). Optional. | e.g. `2027-02-20` |

## `complaints`

Customer complaints about an outlet (clauses 9 and 10-12).

| Column | Type | Meaning | Allowed values or example |
|---|---|---|---|
| `complaint_id` | text | The bank's ID for the complaint. | e.g. `CMP-0001` |
| `outlet_id` | text | Outlet the complaint is about. | e.g. `OUT-001-1` |
| `file_id` | text | The file it concerns, if known. Optional. | e.g. `F-000123` |
| `received_at` | date | Date the bank received the complaint. | e.g. `2027-03-02` |
| `category` | text | What the complaint is about. | `account_not_requested`, `wrong_fees`, `poor_service`, `data_misuse` |

## `fraud_confirmed`

Accounts the bank has confirmed were used to receive stolen money, with the customer details recorded at the time. Includes accounts opened before the agent channel.

| Column | Type | Meaning | Allowed values or example |
|---|---|---|---|
| `account_ref` | text | The file ID, or another account reference for accounts not opened by an agent. | e.g. `F-000123` |
| `confirmed_at` | date | Date the bank confirmed the fraud. | e.g. `2027-04-10` |
| `source` | text | How it was found. | `police_request`, `internal_investigation`, `customer_report` |
| `phone` | text | Customer phone on the account. | e.g. `PH-0012345` |
| `national_id` | text | Customer national ID on the account. | e.g. `29504152401234` |
| `address_id` | text | Customer address on the account. | e.g. `ADDR-004567` |

## `audit_decisions`

The auditors' decisions. Empty at the start; the demo fills it as files are reviewed.

| Column | Type | Meaning | Allowed values or example |
|---|---|---|---|
| `review_id` | text | ID of the review. | e.g. `REV-0001` |
| `file_id` | text | The file reviewed. | e.g. `F-000123` |
| `reviewed_at` | date | Date of the review. | e.g. `2027-03-05` |
| `reviewer` | text | Who reviewed it. | e.g. `auditor-1` |
| `outcome` | text | What the reviewer decided. | `no_problem`, `defect_fixed`, `defect_escalated`, `fraud_suspected` |
| `note` | text | Short explanation. Optional. |  |

## Documents each product needs

An illustrative rule set for the demo, not a bank's real policy. A bank sets its own (clause 7-4 and EMLCU procedures). Inclusion products need fewer documents because simplified due diligence applies to them.

| Product | Circular clause | Required documents |
|---|---|---|
| `inclusion_account` | 4-3 | `national_id_copy` |
| `wallet` | 4-3 | `national_id_copy` |
| `standard_account` | 4-3 | `national_id_copy`, `address_proof` |
| `card_delivery` | 4-5 | `national_id_copy` |
| `loan_application` | 4-4 | `national_id_copy`, `income_proof` |
