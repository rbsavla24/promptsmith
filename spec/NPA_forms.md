# NPA family — vbpb inventory + mapping into the Rezolv Prompt Builder

Source: `/tmp/claude-0/s/125375645661/scratchpad/vbpb/vbpb.html` (app "Voice Bot Prompt Builder" — "Create collection-call prompts in a few guided steps").
Schema = inline JSON (`version, common_fields, fields(55), archetypes(4), app, steps`); modules = `<script id="vb-modules">` (5 manifests), merged by `mergeModules()` (~l.858).
Shots: `shots/npa_home.png` (call type), `npa_presets.png` (templates), `npa_step1..4.png` (details / pay / says / extras), `npa_ours_home.png`, `npa_ours_wizard.png`.

## 1. vbpb inventory (verbatim)

### 1.1 vbpb flow
Call type (4 cards) → "Choose a starting template" (presets) → 5 steps: **Your details** · **How customers pay** · **What the bot says** · **Extras** · **Review & copy**. Field `step:"technical"` renders inside Extras as a collapsed "For technical setup — 3 settings, usually left as they are". Step status chips: `In progress` / `Done` / `Needs attention: <msg>`. Fixed values show as "Fixed for this call type (n)".

### 1.2 Archetypes
| id | label | description | best_for | presets (label — description) |
|---|---|---|---|---|
| settlement | Settlement offer | Offers an approved settlement and gets it paid or promised on the call. | Overdue loans with a pre-approved settlement amount and deadline. | Single payment — The customer pays the settlement in one go by the deadline. · Two payments — Full amount, or two parts with two dates if the customer needs it. · Credit-report trigger — Two payments, plus wording tailored to what the credit report shows (needs approval). |
| waiver | Settlement with negotiation | Offers a settlement with room for one extra discount, and passes serious counter-offers to your team. | Overdue loans where some negotiation on the discount is allowed. | Standard — One settlement amount with one extra discount step. |
| stabilize | EMI recovery (no settlement) | Gets the largest realistic payment towards overdue EMIs before month end. | Overdue loans with several EMIs pending and no settlement on offer. | Standard — Full overdue first, then a minimum by month end. |
| legal | Legal-notice follow-up | Follows up on legal notices that went unanswered and asks for payment today or a firm date. | Accounts where legal notices have already been sent. | Standard — Firm follow-up on two unanswered legal notices. |

Preset values: settlement/Single `payment_structure=one_shot, trigger_mode=off, ptp_window_days=2, pay_link on, cash_partner/branch off, callback on, all 3 mentions on`; Two = same + `two_shot`; Credit-report = `two_shot, per_call, style_pack_r2r4 on, all 4 lanes on`. waiver `step 25 / capture 30 / far 35, loan_id_label "Loan Contract Number"`. stabilize `bureau_word सिबिल, care_hours default, link+branch+field pickup on, settlement_request_reply plain_no`. legal `bureau_word CIBIL, pay_link off, part_payment on, ptp_window_days 3`.
Common fields excluded: stabilize drops `path_e_hospital, path_e_helpline, helpline_number`; legal drops those + `path_e_death_cert`.
Tools (all): `@||send_payment_link||`, `@||end_call||`.

Runtime vars (name — desc):
- **settlement**: customer_name, total_due, discount_percent, settlement_amount, installment_1_amount / installment_2_amount (two_shot only), offer_date, installment_2_date, mobile_last4, loan_last4 (if `loan_digits_source=variable`), trigger_route / new_credit_taken (if per_call), new_credit_product (per_call + newcredit_applied), client_loan_id (if `function`; "never spoken").
- **waiver**: customer_name, total_due, discount_percent, settlement_amount, offer_date ("internal, never spoken"), waiver_step_amount / waiver_capture_max_amount / waiver_far_amount ("computed by the dialler at the configured %, secret scale, never spoken"), mobile_last4, loan_last4, client_loan_id.
- **stabilize**: customer_name, product_name, total_due, emi_amount, days_overdue ("never spoken"), next_emi_date, loan_last4, client_loan_id.
- **legal**: customer_name, product_name, pending_amount, days_overdue, months_unpaid, notice_1_date, notice_2_date, loan_last4 / client_loan_id (only with BBPS).

### 1.3 Fields (55). `req*` = required_when_visible. Help = vbpb `plain`.
**Your details**
| key | label | type / options | default | req | shows / applies | help |
|---|---|---|---|---|---|---|
| bank_name | Company name | text | "" | yes | all | The name the bot says on the call, exactly as customers know it. |
| agent_name | Bot's name | text | Asha | yes | all | The name the bot introduces itself with. For a male voice, a name like Arjun fits. |
| agent_gender | Bot's voice | select Female/Male | female | yes | all | The bot speaks about itself in this voice (Hindi verb forms follow it). |
| toll_free | Customer-care number | text (derive spoken digits) | "" | yes | all | …Write it in groups, as it should be read out. |
| care_hours | Customer-care days and hours | text | Monday to Saturday in office hours | – | stabilize | Said together with the customer-care number. |
| operating_model | Do customers have branches they can visit? | select We have branches / We don't have branches | branch | yes | all | Without branches, the bot sends every request (…) to the customer-care number. |
| branch_open / branch_close | Branches open at / close at | time | 10:00 / 14:00 | – | hidden if branchless | Branch opening hours, used if a customer asks about visiting. |
| call_window_start | Calls allowed from | time | 09:00 | yes | all | Call-backs and reminders are only promised inside these hours. Allowed range: 8 AM to 7 PM. |
| call_window_end | Calls allowed until | time | 19:00 | yes | all | Must be 7 PM or earlier. |

**How customers pay** (section "Ways to pay": "Turn on at least one. Each one you turn on adds its own steps to the conversation.")
| key | label | type | default | applies / fixed | help |
|---|---|---|---|---|---|
| pay_link | Payment link (WhatsApp / SMS) | checkbox | on (legal: off) | all | The bot sends a payment link during the call and guides the customer through paying. |
| link_journey | Steps on your payment page | journey standard/custom | standard | if pay_link | Standard uses the usual page steps. Custom lets you write your own…, one line per step. |
| payment_page | What the payment page looks like | select `login_pay_other_amount` "Customer logs in, then picks "Pay Other Amount"" / `amount_box` "Link opens straight to an amount box" | login… | settlement, if pay_link | Pick the one that matches your real payment page… |
| link_channels | Where the link is sent | text | WhatsApp and SMS | if pay_link | Said when the bot sends the link. |
| loan_id_label | What your payment page calls the loan number | text | loan account number | settlement, waiver | Used only in the payment-link login step… |
| pay_cash_partner | Cash at a partner store | checkbox | on | settlement, waiver (fixed off else) | Customers can pay cash at a nearby partner store. |
| cash_partner | Partner store name | text req* | "" | if pay_cash_partner | The bot says "your nearest …" followed by this name. |
| pay_branch | At a branch | checkbox | off | settl/waiver/stab; legal fixed on ("always offered on legal-notice calls"); hidden if branchless | Customers can pay at their nearest branch. |
| pay_field_pickup | Cash collection by your field team | checkbox | on | stabilize only | Customers can ask for someone to collect the cash. |
| pay_bbps | Bill Payments in a UPI app (BBPS) | checkbox | off | all | The bot guides the customer to pay under Bill Payments in apps like Google Pay or PhonePe. |
| bbps_biller_name | Company name exactly as listed under Bill Payments | text req* | "" | if pay_bbps | Customers search for this name in the app, so it must match exactly. |
| bbps_biller_alt | Other name it may show as (optional) | text | "" | if pay_bbps | Suggested if the first name is not found. |
| bbps_number_label | What the app asks the customer to enter | text | loan account number | if pay_bbps | …reads out only its last four digits. |
| bbps_apps | Apps the bot may name | text | Google Pay, PhonePe, Paytm, CRED | if pay_bbps | The bot names only these apps. |
| pay_app | Your own mobile app | checkbox | off | all | The bot guides the customer to pay in your company's app. |
| app_name | App name | text req* | "" | if pay_app | As customers know it. |
| app_journey | Steps to pay in the app | journey | standard | if pay_app | Standard uses the usual app steps. Custom lets you write your own… |

**What the bot says**
| key | label | type / options | default | applies / fixed | help |
|---|---|---|---|---|---|
| payment_structure | Can customers pay the settlement in two parts? | toggle one_shot "No - one payment" / two_shot "Yes - full amount or two parts with two dates" | one_shot (req) | settlement | With two parts, the bot first asks for the full amount and offers the split only if the customer needs it. |
| waiver_step_pct | Extra discount the bot may offer once (%) | number | 25 (req) | waiver | Offered only after the customer pushes back on the first discount. |
| waiver_capture_max_pct | Highest discount request passed to your team (%) | number | 30 (req) | waiver | A customer's counter-offer up to this is passed on for review; never promised. |
| waiver_far_pct | Upper reference point (%) | number | 35 | waiver | Used only for internal comparison; never said. |
| part_payment | Accept part of the amount today? | checkbox | on | legal; fixed settlement on / waiver off / stabilize on | The bot takes what the customer can pay now and asks when the rest will come. |
| later_ptp | Accept a promise to pay on a later date? | checkbox | on | fixed on for all 4 | If today is not possible, the bot notes a date the customer commits to. |
| ptp_window_days | If the customer promises to pay later, how many days ahead can the promised date be? | number | 2 | settl/waiver/legal | Never said to the customer. |
| mention_credit | The effect on the credit record | checkbox | on | settl/waiver/legal; stab fixed on | e.g. "The overdue shows on your credit record." |
| mention_field_visit | A follow-up visit at the address | checkbox | on | settl/waiver/stab; legal fixed off ("never mentioned on legal-notice calls") | Always said as a possibility, never as a threat. |
| mention_legal | Possible legal action | checkbox | on | settl/waiver/stab; legal fixed on ("it is the purpose of the call") | Always said as a possibility, never as a threat or with a date. |
| language_switch | When should the bot switch to English? | select explicit_request "Only when the customer asks (recommended)" / auto_detect "As soon as the customer speaks English" | explicit | all | The bot starts in Hindi. |
| callback_offer | Offer to call back at a time the customer picks? | checkbox | on | settl/legal; fixed on waiver/stab | …the time must be inside calling hours. |
| settlement_request_reply | If the customer asks for a settlement | select plain_no "Say there is no settlement" / team_callback "Pass the request to the team (they call within 24-48 hours)" | plain_no | stab/legal | The bot never promises an amount. |
| path_e_death_cert | If a customer has passed away, tell the family how to submit the death certificate? | checkbox | on | not legal | Branch or customer-care number, depending on your branches setting. |
| path_e_hospital | If the customer or family is in hospital | select resume_soft "Ask gently if they can talk, then continue softly" / end_call "End the call kindly" | resume_soft | settl/waiver | – |
| path_e_helpline | Share a helpline number if a customer sounds in danger? | checkbox | off | settl/waiver | Only with a helpline you have approved. |
| helpline_number | Helpline number | text | "" | if path_e_helpline (required_if) | Write it the way it should be read out. |
| bureau_word | What should the bot call the credit record? | select "credit score (no bureau named)" / CIBIL / "सिबिल (in Hindi script)" | credit score | all | The bot uses only this word. |

**Extras** ("Optional add-ons for this call type. Needs approval stays off until you enter your compliance approval reference. Needs review works straight away, but have your compliance team read the wording before going live.")
| key | label | type | default | applies | help |
|---|---|---|---|---|---|
| trigger_mode | Tailor the call to what the credit report shows? | select off "No" / per_call "Yes - your dialler tells the bot which situation applies on each call" | off | settlement | Needs two-part payments and the credit-record mention. Each situation needs an approval before use. Tooltip: Your dialler sends a code per call (TRG_REPAYING, TRG_STRESS, TRG_NEWCREDIT or TRG_NONE). Calls with no matching situation run as a normal call. |
| lane_repaying | Customer is paying other lenders but not you | checkbox signoff | off | if per_call | "It belongs on the same list - and this one has a discount." |
| lane_stress | Customer's other loans are falling behind too | checkbox signoff | off | if per_call | One loan at a time, start small, in a warm tone. |
| lane_newcredit_applied | Customer has applied for new credit | checkbox signoff | off | if per_call | Settle before the new credit is decided. |
| lane_newcredit_taken | Customer has recently taken a new loan | checkbox signoff | off | if per_call | Don't carry the old overdue alongside the new payments. |
| cibil_lanes_approval | Approval reference | text req* | "" | if per_call | Required before these situations can be used. Printed in the generated files. |
| style_pack_r2r4 | Extra conversation polish | checkbox | off | settlement | Adds more response patterns, natural fillers and ways of hearing a "no". Test on sample calls first. |

**For technical setup** (collapsed)
| key | label | type / options | default | help |
|---|---|---|---|---|
| loan_digits_source | Where the loan's last four digits come from | select function "Looked up during the call (needs the client_loan_id variable)" / variable "Sent by the dialler as loan_last4" | function (req) | Leave as is unless your technical team says otherwise. |
| keys_include_other_text | Add a free-text reason field to the call-analysis keys | checkbox | off | Off for most setups. |
| runtime_aliases | Variable names used by your dialler | aliases; preset "Alternate dialler names (callee_name, installment_1, emi1_duedate…)" | {} | Only if your dialler sends values under different names: map our name to theirs. |

### 1.4 Modules (5) — each adds `mod_<id>` checkbox (+ `mod_<id>_approval` "Approval reference" if signoff); no extra fields; slot contributions in brackets
| id | title (summary_label) | category | compliance | hosts | requires / conflicts | plain | slots | extra runtime vars |
|---|---|---|---|---|---|---|---|---|
| vehicle_surrender | Vehicle surrender as a last option (Vehicle surrender (last option)) | Conversation rule | signoff | settlement, waiver | – | For vehicle loans: at the very end, if the customer still says they can pay nothing at all, the bot may mention - once, as their own choice - that they can surrender the vehicle voluntarily. Needs approval. | waiver VEHICLE_1–8 (replaces 2,6,7,8); settlement OFFER, LADDER, FAQ | – |
| settlement_track_wording | Softer wording for visit and legal mentions (Softer visit / legal wording) | Wording option | signoff | settlement, waiver | ✗ trigger_mode=per_call, ✗ settlement_notice_ladder | The bot speaks of the field-visit and legal-recovery process for overdue accounts in general, as a possibility - never as a step against the customer - and avoids a list of harsh words. Needs approval. | CONSEQUENCE | – |
| stab_settlement_offer | Settlement offer for EMI recovery (Settlement offer) | Different call flow | review | stabilize | ✗ settlement_request_reply=team_callback | Lets the EMI-recovery bot offer one approved settlement (amount, discount, deadline) when the customer asks for one or says the full amount is too much. Have it reviewed before use. | OFFER, FAQ | settlement_amount, discount_percent, offer_date |
| settlement_notice_ladder | Legal-notice steps in the settlement call (Legal-notice steps) | Different call flow | signoff | settlement | needs mention_legal=on; ✗ per_call, ✗ settlement_track_wording | If two legal notices were sent, the bot can mention them near the end, then a possible Lok Adalat referral - calmly, with no date. Needs approval and the legal-action mention. | CONSEQUENCE, FAQ | notice_1_date, notice_2_date |
| legal_settlement_offer | Settlement offer at the end of a legal follow-up (Settlement offer at the end) | Different call flow | review | legal | ✗ settlement_request_reply=team_callback | After the customer refuses, or when they ask, the bot offers the one approved settlement once, with its deadline. Have it reviewed before use. | LADDER, CALL_DATA | settlement_amount, discount_percent, offer_date |
All modules also contribute ANALYZER_* slots to `6_Analyzer.md`. vbpb card chips: `Needs approval` / `Needs review`, `Needs: <x>`, `Can't be used with: <x>`.

### 1.5 Lint
Blocking (export disabled; toast "Finish the items listed first" / "Fix the highlighted settings first"): `at_least_one_of, forbid_combo, required, required_if, order, call_window, journey_empty, journey_secret_ask, module_locked, module_requires, module_conflict, locked`.
| rule | message (verbatim) |
|---|---|
| required | "Enter the <label>" (≤4 words) / "Fill in: <label>"; overrides: "Enter the BBPS biller name", "Enter the app name", "Enter the partner store name" |
| required_if | "<label> is required when <field> = <value>" (helpline) |
| call_window | "<label> <t> is outside 08:00–19:00 (RBI calling window)" · "<label>: '<v>' is not a time (HH:MM or decimal hours)" |
| order (waiver) | "step < capture max < far (waiver_step_pct=…, …)" |
| at_least_one_of | "Choose at least one way for customers to pay." · stabilize: "Tick at least one: a follow-up visit at the address, or possible legal action." |
| forbid_combo (settlement) | "The credit-report trigger needs two-part payments: switch on "Can customers pay the settlement in two parts?", or turn the trigger off." · "Pick at least one credit-report situation, or turn the trigger off." · "The "link opens straight to an amount box" page works only with two-part payments." · "The credit-report trigger needs "The effect on the credit record" ticked under consequences." |
| journey_empty | "<label>: add at least one step, or switch back to the standard journey." |
| journey_secret_ask | "<label>, step n: asks the customer to share a PIN / OTP / CVV / password. The bot must never ask for these…" |
| module_locked / locked | "<title> needs an approval reference before it can be used." / "The n "<section>" options you turned on need an approval reference before they can be used." |
| module_requires / module_conflict | "<title> needs <x>." / "<title> can't be used with <x>." |
Warnings: `journey_no_amount` ("none of your steps mentions the amount…"), `journey_step_long` ("longer than 220 characters — one short instruction per step works best."), `journey_raw_amount` ("contains a typed amount — amounts come from runtime variables and are spoken in words."). Text lints on rendered files: errors `undeclared_runtime_var` ("@{{x}} is not in this archetype's runtime_vars."), `stray_end_call`, `bare_end` ("Bare [END] — use @||end_call||."), `bare_send_payment_link`, `greetings_date` ("@((greetings)) — use @((greetings.date))."), `bank_casing` ("'x' — must be '<bank>'."), `customer_gendered_form`, `decimal_clock`; warns `tool_not_allowed`, `agent_gender` ("Female agent selected but masculine…"), `customer_address`, `customer_gendered_form_implicit`, `digits_in_hindi_speech`; plus hygiene `punct_doubled, quote_fragment, unbalanced_quotes, empty_answer, double_space, dangling_substep, dangling_connector`.

### 1.6 Output (ZIP `<bank-slug>_<arch>_<stamp>.zip`, folder of same name)
`1_First_Message.md`, `2_Objective.md`, `3_Response_Guidelines.md`, `4_Conversation_Flow.md`, `5_FAQs.md`, `6_Analyzer.md`, `post-call-analysis-keys.json`, `RINGG_VARIABLES.md`, `APPROVALS.md` (only if any approvals), `config.json` (tool, schema_version, goldens_hash, archetype, preset, preset_changed, values, approvals, saved_at). Approvals are never written into prompt files.

## 2. Mapping into our design

### 2.1 Home family card
- Title (plain words): **Written-off and long-overdue loans**
- Team name tag: `NPA · Settlement & recovery`
- Count: `4 bots`
- Intro: "Loans that are far behind or written off. The bot offers an approved settlement, recovers overdue EMIs, or follows up on legal notices — always calmly, never as a threat."
- Order: 4th family, after Pre-Due PDM.

### 2.2 VariantCards (eyebrow · status · title · meta · chips · `Set up`)
| archetype | eyebrow | title | meta (team name) | chips |
|---|---|---|---|---|
| settlement | Settlement | Settle in one or two payments | NPA Settlement · Letter / 2-Shot | `Settlement`, `Credit-report option` |
| waiver | Settlement | Settle, with one extra discount | NPA Waiver · negotiation | `Settlement`, `Counter-offers to team` |
| stabilize | No settlement | Recover overdue EMIs | NPA Stabilize · EMI recovery | `Field visit`, `Legal notice` |
| legal | Legal notice | Follow up on unanswered legal notices | NPA Legal · 2 notices sent | `Legal notice`, `Branch payment` |
Status `Live` for all. Card subtitle = vbpb `description`; tooltip/“Best for” line = vbpb `best_for`.
Presets for settlement are NOT separate cards: they become the first Set up question (§2.4 "Payment plan").

### 2.3 Wizard ("Start a new bot")
Existing Q1 unchanged. Insert **one new question after "Post-due"**, before the PTP question:
- key `npa` — **"How far behind is this account?"**
- help: "Written-off or long-overdue accounts use a different kind of call — settlement, EMI recovery or legal follow-up."
- options:
  - `no` **Up to 90 days overdue** — "Regular collection" → continues to existing `ptp` → `dpd` (all 6 outcomes unchanged)
  - `yes` **Over 90 days, or written off** — "NPA · settlement and recovery" → `npa_offer`
- trail chips: `Up to 90 days` / `NPA`

Follow-ups (one decision per screen):
1. `npa_offer` — **"Is a settlement approved for this account?"** help: "A settlement is a one-time reduced amount your team has signed off." 
   - **Yes, a fixed amount** — "Customer pays it in one or two parts" → `settlement`
   - **Yes, with room to negotiate** — "One extra discount, bigger asks go to your team" → `waiver`
   - **No settlement** — "Recover the overdue instead" → `npa_legal`
   - trail: `Settlement` / `Negotiable` / `No settlement`
2. `npa_legal` (only after "No settlement") — **"Have legal notices already been sent?"** help: "If two notices went unanswered, the call follows them up."
   - **Yes, notices sent** — "Firm follow-up on the notices" → `legal`
   - **No** — "Focus on paying overdue EMIs" → `stabilize`
   - trail: `Notices sent` / `No notices`
Result card names: `NPA · Settlement offer` (why: "NPA · settlement approved · one or two payments"), `NPA · Settlement with negotiation` ("NPA · negotiable settlement · counter-offers go to your team"), `NPA · Legal-notice follow-up` ("NPA · no settlement · legal notices sent"), `NPA · EMI recovery` ("NPA · no settlement · no notices").

### 2.4 Set up — 6 sections (SectionNav order). Fields shown only if the archetype has them; fixed values render as read-only "Set for this call type" rows with vbpb `fixed_note` text.
**1. About your company** — bank_name ("Company name", team: Bank name), agent_name, agent_gender, toll_free, care_hours (stabilize), operating_model, branch_open/close (nested under "We have branches").
**2. Calling hours** — call_window_start, call_window_end. Help: "The bot only promises call-backs inside these hours. Allowed: 8 AM to 7 PM." Spoken previews (EN/HI) shown under each time, as vbpb does.
**3. The offer** (per archetype)
- settlement: **Payment plan** radio = presets as plain choices: "One payment" / "Full amount, or two parts" (= payment_structure; team name "Letter / 2-Shot"); ptp_window_days "Latest promise date (days from today)" help "Never said to the customer."; part_payment fixed row.
- waiver: three numbers in one group "Discount limits" — waiver_step_pct "Extra discount the bot may offer once", waiver_capture_max_pct "Highest request passed to your team", waiver_far_pct "Upper reference point (never said)"; inline amber if out of order. Marked **Needs review** (money terms).
- stabilize: settlement_request_reply "If the customer asks for a settlement".
- legal: part_payment, ptp_window_days, settlement_request_reply.
**4. How customers pay** — toggles with nested fields (only visible when on):
- Payment link → link_channels, payment_page (settlement), link_journey (Standard / Write my own), loan_id_label
- Cash at a partner store → cash_partner
- At a branch · Field cash pickup (stabilize)
- Bill Payments (BBPS) → bbps_biller_name, bbps_biller_alt, bbps_number_label, bbps_apps
- Your own app → app_name, app_journey
Section help: "Turn on every way your customers can pay. The bot only offers what's on."
**5. What the bot may say** — group "Consequences it may mention" (mention_credit, mention_field_visit, mention_legal); group "Call handling" (language_switch, callback_offer, bureau_word "Word for the credit record"); group "Sensitive moments" (path_e_death_cert, path_e_hospital, path_e_helpline → helpline_number). Sensitive moments carries a **Needs review** tag.
**6. Add-ons** — modules + settlement extras as toggles (§2.5), then collapsed **Advanced — for your technical team** (loan_digits_source, keys_include_other_text, runtime_aliases); collapsed by default, summary "3 settings, usually left as they are".

Help rewrites (meaning unchanged; vbpb label kept as team name in grey):
- toll_free: "Write it in groups, the way the bot should read it out."
- operating_model: "No branches? The bot sends every request — number change, disputes, documents — to customer care."
- waiver_capture_max_pct: "Counter-offers up to this go to your team for review. The bot never promises them."
- mention_legal: "Only ever as a possibility — no threat, no date."
- payment_page: "Pick what your real page shows, so the bot describes it correctly."
- loan_digits_source: "Leave as is unless your technical team asks."

### 2.5 Add-ons (Section 6) — card toggles; label = plain title, sub = vbpb `plain`, tag `Needs sign-off` (signoff) or `Needs review` (review)
| toggle (our label) | team name | shown for | tag | nested when on |
|---|---|---|---|---|
| Tailor the call to the credit report | Credit-report trigger · CIBIL lanes | settlement | Needs sign-off | 4 situation checkboxes (lane_*), Approval reference (cibil_lanes_approval) |
| Extra conversation polish | Style pack R2–R4 | settlement | – | – (help adds "Test on sample calls first.") |
| Vehicle surrender as a last option | vehicle_surrender | settlement, waiver | Needs sign-off | Approval reference |
| Softer wording for visits and legal | settlement_track_wording | settlement, waiver | Needs sign-off | Approval reference |
| Mention the legal notices near the end | settlement_notice_ladder | settlement | Needs sign-off | Approval reference; note "Adds notice_1_date, notice_2_date to Ringg" |
| Offer a settlement if asked | stab_settlement_offer | stabilize | Needs review | note "Adds settlement_amount, discount_percent, offer_date to Ringg" |
| Offer a settlement at the end | legal_settlement_offer | legal | Needs review | same note |
Dependency lines under each card (amber text, card stays clickable): "Needs: Possible legal action switched on" / "Can't be used with: Credit-report trigger". Signoff toggles stay **Off in output** until an approval reference is entered: show "Waiting for approval reference" pill.

### 2.6 Lint → ActionBar / Review
**Blockers** ("Fix before you build"; ActionBar Build disabled, count badge, click jumps to field):
| vbpb rule | our wording |
|---|---|
| required | "Add the company name" / "Add the partner store name" / "Add the name shown under Bill Payments" / "Add the app name" / "Add the approval reference" |
| required_if helpline | "Add the helpline number, or turn off sharing a helpline." |
| call_window | "Calls can only be from 8 AM to 7 PM. Change 'Calls allowed until'." / "That isn't a time — use HH:MM." |
| order (waiver) | "Discount limits must go up: extra discount < highest request < reference point." |
| at_least_one_of pay | "Turn on at least one way to pay." |
| at_least_one_of stabilize | "Let the bot mention at least one: a follow-up visit or possible legal action." |
| forbid_combo ×4 | "The credit-report option needs the 'Full amount, or two parts' plan." · "Pick at least one credit-report situation, or turn the option off." · "A page that opens straight to an amount box only works with two parts." · "The credit-report option needs 'The effect on the credit record' switched on." |
| journey_empty | "<Steps>: add a step, or go back to the standard steps." |
| journey_secret_ask | "Step n asks for a PIN, OTP, CVV or password. The bot must never ask for these." |
| module_locked / locked | "<Add-on> is waiting for an approval reference." |
| module_requires / module_conflict | "<Add-on> needs <x> switched on." / "<Add-on> can't be on with <x>. Turn one off." |
| text errors (undeclared var, bare [END], bare link, greetings, bank casing, gendered form, decimal clock) | Group as "Built prompt has a problem — n items" with file + line; these indicate template bugs, show "Tell the builder team" link. |
**Attention** (amber, non-blocking, Review page "Worth a look"): journey_no_amount "None of your steps mention the amount. The bot says it anyway — consider adding one."; journey_step_long "Step n is long. One short instruction per step works best."; journey_raw_amount "Step n has a typed amount — amounts come from Ringg variables."; agent_gender / customer gendered implicit / customer_address / digits_in_hindi_speech / tool_not_allowed / hygiene → "Wording check: <file> line n".
Approvals strip on Review: one pill per approved item — "<title> · ref <ref>", tooltip "Saved in config.json and APPROVALS.md; never written into the prompt".

### 2.7 Review & build output
File list (same tab layout as other families): `1_First_Message.md`, `2_Objective.md`, `3_Response_Guidelines.md`, `4_Conversation_Flow.md`, `5_FAQs.md`, `6_Analyzer.md`, `post-call-analysis-keys.json`, `RINGG_VARIABLES.md`, `APPROVALS.md` (only with approvals), `config.json`. Ringg panel = archetype runtime_vars filtered by show_if + active module vars, columns name / what it is / format / example; mark `client_loan_id` "custom variable · never spoken". Tools line: `@||send_payment_link||`, `@||end_call||`. Download: `Download all (.zip)` → `<company-slug>_<archetype>_<stamp>.zip`; "Save setup" → `<…>_config.json`.
