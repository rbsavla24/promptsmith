# VARIABLES

**INPUT (wire before first call; a blank token blocks call initiation):** `callee_name`, `emi_amount` (Hindi words), `emi_amount_en` (English words), `due_date`, `product_label` (MANDATORY — spoken in the opening & asks; call fails to initiate if blank), `get_loan_4_digits`.

**OUTPUTS (do NOT add as Ringg inputs):** `disposition`, `reason`, `refusal_tier`, `callback_date`, `callback_time`, `payment_link_sent`, `payment_action_claimed`, `nach_link_to_send`, `ptp_date`, `ptp_time`.

**Constants:** support number "एक, आठ। शून्य, शून्य, दो। छह, छह। तीन, शून्य, तीन। शून्य।" / "one, eight. zero, zero, two. six, six. three, zero, three. zero"; calling hours 9 AM–7 PM.

**Note:** the routing key that selects this bot is set by campaign assignment; it is not referenced in-prompt.