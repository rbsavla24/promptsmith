# Runtime variables — Sample Finance EMI recovery (no settlement)

| Variable | Format | Example | Description | Used |
|---|---|---|---|---|
| `@{{customer_name}}` | text | Customer | Customer name as it should be spoken (always followed by जी) | yes |
| `@{{product_name}}` | text | personal loan | Product as spoken | yes |
| `@{{total_due}}` | integer rupees | 88000 | Full overdue including charges (also the cap of the minimum) | yes |
| `@{{emi_amount}}` | integer rupees | 10000 | One EMI | yes |
| `@{{days_overdue}}` | integer | 211 | Days past due today (drives the EMI-count table; never spoken) | yes |
| `@{{next_emi_date}}` | DD Month YYYY, or in figures DD-MM-YYYY / DD/MM/YYYY / YYYY-MM-DD | 13 January 2027 | Next EMI due date | yes |
| `client_loan_id` (custom variable, required) | text (the client's loan id) | LN0012345678 | used by get_loan_4_digits; never spoken | not spoken |
