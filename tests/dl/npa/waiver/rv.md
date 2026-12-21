# Runtime variables — Sample Finance Settlement with negotiation

| Variable | Format | Example | Description | Used |
|---|---|---|---|---|
| `@{{customer_name}}` | text | Customer | Customer name as it should be spoken (always followed by जी) | yes |
| `@{{total_due}}` | integer rupees | 54000 | Full amount owed today, net of payments | yes |
| `@{{discount_percent}}` | number | 20 | Base settlement discount | yes |
| `@{{settlement_amount}}` | integer rupees | 43200 | Settlement amount at the base discount | yes |
| `@{{offer_date}}` | DD Month YYYY, or in figures DD-MM-YYYY / DD/MM/YYYY / YYYY-MM-DD | 15 January 2027 | Offer end date - internal, never spoken | yes |
| `@{{waiver_step_amount}}` | integer rupees | 40500 | total_due x (1 - waiver_step_pct/100) - MUST be computed by the dialler at the configured waiver_step_pct (secret scale, never spoken) | yes |
| `@{{waiver_capture_max_amount}}` | integer rupees | 37800 | total_due x (1 - waiver_capture_max_pct/100) - computed at the configured %, secret scale | yes |
| `@{{waiver_far_amount}}` | integer rupees | 35100 | total_due x (1 - waiver_far_pct/100) - computed at the configured %, secret scale | yes |
| `@{{mobile_last4}}` | 4 digits | 9876 | Last 4 digits of the registered mobile | yes |
| `client_loan_id` (custom variable, required) | text (the client's loan id) | LN0012345678 | used by get_loan_4_digits; never spoken | not spoken |
