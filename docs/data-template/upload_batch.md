# Batch template: uploading agents' files on the website

`upload_batch.csv` is the empty template for the website's **Upload a batch** screen (`#/upload`). One row is one customer file an agent sent to the bank, with its identity check and the dates its documents arrived. CSV (UTF-8) or Excel both work. The platform checks the batch together with the bank's existing files and its confirmed-fraud list, so shared phones, repeated national IDs and fraud links are found across both. The file is not stored; the result stays in the browser tab.

Values may be written in different ways: dates as `1991-04-12`, `12/04/1991` (always read day first) or Excel date cells, Arabic or Western digits, mobile numbers with or without `+20`, and `-` or `N/A` for an empty cell. CSV files may use commas, semicolons or tabs, in UTF-8 or Arabic Windows text. A two-digit year or an impossible date is not guessed. Empty or unreadable customer details are flagged (`details_missing`) and never compared with other files. The result screen says what was read differently.

| Column | Required | Values |
|---|---|---|
| `file_id` | yes | The bank's ID for the file; new to the bank and unique in the batch |
| `agent_id`, `outlet_id` | yes | An agent and one of its outlets known to the bank (contract hours and allowed products come from there) |
| `submitted_at` | yes | Date and time, `2027-06-21 10:30` |
| `product` | yes | `inclusion_account`, `wallet`, `standard_account`, `card_delivery` or `loan_application` (the Arabic names also work) |
| `customer_id`, `customer_name`, `family_name` | yes | The family name tells a family sharing a phone from unrelated customers |
| `national_id` | yes | 14 digits; checked against the birth date and gender |
| `birth_date` | yes | `1991-04-12` |
| `gender` | yes | `M` or `F` (ذكر / أنثى also work) |
| `phone`, `address_id` | yes | As the bank stores them |
| `presented_by` | yes | `account_holder` or `proxy` (صاحب الحساب / توكيل also work) |
| `verification_route` | no | `haweya_at_agent`, `agent_in_person` or `referred_from_haweya`; default `agent_in_person` |
| `verification_result` | no | `verified` or `failed`. An empty cell means no result reached the bank, and the file is flagged. If the whole column is missing, this check is skipped and the screen says so |
| `national_id_copy_received`, `address_proof_received`, `income_proof_received` | no | The date each document reached the bank, empty if not yet. Which ones a product needs is in the data dictionary |

Four sample batches (synthetic) come from `python -m src.app.samples`: `01_clean` (40 sound files), `02_mixed` (30 sound, 10 with problems), `03_combined` (32 sound, 6 harmless look-alikes, 22 with problems) and `04_fraud_only` (20 with problems). `data/samples/answer_key.csv` lists what was planted in each file; on all four the platform flags every planted problem and no sound or look-alike file.
