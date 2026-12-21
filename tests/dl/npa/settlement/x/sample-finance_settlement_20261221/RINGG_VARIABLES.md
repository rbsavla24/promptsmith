# Runtime variables — Sample Finance Settlement offer

| Variable | Format | Example | Description | Used |
|---|---|---|---|---|
| `@{{customer_name}}` | text | Customer | Customer name as it should be spoken (always followed by जी) | yes |
| `@{{total_due}}` | integer rupees, no commas, no ₹ | 100000 | Full amount owed today, net of payments | yes |
| `@{{discount_percent}}` | number (12.5 allowed) | 40 | Settlement discount | yes |
| `@{{settlement_amount}}` | integer rupees | 60000 | Full settlement amount | yes |
| `@{{installment_1_amount}}` | integer rupees | 30000 | First installment (two_shot only) | yes |
| `@{{installment_2_amount}}` | integer rupees | 30000 | Second installment (two_shot only) | yes |
| `@{{offer_date}}` | DD Month YYYY, or in figures DD-MM-YYYY / DD/MM/YYYY / YYYY-MM-DD | 31 January 2027 | Offer end date / first-installment date | yes |
| `@{{installment_2_date}}` | DD Month YYYY, or in figures DD-MM-YYYY / DD/MM/YYYY / YYYY-MM-DD | 25 February 2027 | Second-installment date (two_shot only) | yes |
| `@{{mobile_last4}}` | 4 digits | 8090 | Last 4 digits of the registered mobile (link destination) | yes |
| `@{{trigger_route}}` | code | TRG_NEWCREDIT | CIBIL lanes only: TRG_REPAYING, TRG_STRESS, TRG_NEWCREDIT or TRG_NONE - set by the dialler, never spoken | yes |
| `@{{new_credit_taken}}` | TRUE / FALSE | TRUE | CIBIL lanes only, on TRG_NEWCREDIT: TRUE if a new loan has started, FALSE if only applied | yes |
| `client_loan_id` (custom variable, required) | text (the client's loan id) | LN0012345678 | used by get_loan_4_digits; never spoken | not spoken |

Compliance approvals: Customer is paying other lenders but not you: CMP-2291
