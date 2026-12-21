# PDM (Pre-Due) forms — extracted from bench.html

Source: `/tmp/claude-0/s/125375645661/scratchpad/bench/bench.html` (static markup lines 1904–1948, engine `paneCtl()` ~3672–3790, guardrails `panes.js` ~3960–4135, `r3.js` relayout ~5375–5930, scope `VARIANTS` ~4744). Wording below is verbatim. Wherever the live UI (after the r3 relayout) differs from the raw markup, both are given.

Shots: `shots/pdm_LR_full.png` (Maintain, Low risk), `shots/pdm_NN_full.png` and `shots/pdm_HRP_configure.png` (Pay-Now), `shots/pdm_LR_output.png` / `shots/pdm_NN_output.png` (Output), `shots/pdm_gate_vehicle.png` (review gate card).

---

## 0. Variant → pane mapping (the four PDM variants)

| Variant name (resolved) | Registry row label | Pane | Scope sets | Scoped (locked) control | `why` line (shown on result card) | Scope path (stored) |
|---|---|---|---|---|---|---|
| PDM · Low risk | PDM LR | `p-pdmMaintain` | `pdmM_hr=false` | `pdmM_hr` | NACH registered · low risk · mandate auto-debits, no in-call payment | Pre-due · NACH registered · Low risk |
| PDM · High risk | PDM HR no PL | `p-pdmMaintain` | `pdmM_hr=true` | `pdmM_hr` | NACH registered · high risk · bounce-history mention, no in-call payment | Pre-due · NACH registered · High risk · Mandate only |
| PDM · High risk + on-call payment | PDM HR w/ PL | `p-pdmPayNow` | `pdmP_hr=true`, `pdmP_nach=true` | `pdmP_hr`, `pdmP_nach` | NACH registered · high risk · co-guided pay-now on the call | Pre-due · NACH registered · High risk · Pay on call |
| PDM · NACH not registered + on-call payment | PDM Non-NACH w/ PL | `p-pdmPayNow` | `pdmP_nach=false` | `pdmP_nach` | No mandate · pay-now on the call + NACH-registration pitch | Pre-due · No mandate |

**Scoped rows are LOCKED, not hidden** (in the live file). The engine comment says: hiding them let a later build inherit a hidden lever and ship the wrong bot. On a scoped row:
- the checkbox is `disabled` + `aria-disabled="true"`, and `data-r3-lockedby="scope"`
- the row gets class `nu-r3-scoped` (greyed out)
- a tag reading **`set by scope`** (with a lock icon) is appended to the row title

Note: for the NN variant, `pdmP_hr` is NOT scoped. It stays editable at its pane default (ON).

Pane-level attributes written on open: `data-r3-variant-name` (the variant name) and `data-r3-scope-path` (the trail).

The **Scope card** at the top of Configure shows only the pane name, not the variant name: `Scope` … `PDM · Maintain-Balance` or `Scope` … `PDM · Pay-Now`.

---

## 1. Page chrome around both PDM panes (live UI)

- Header, left: back button **`← Registry`**. On the Output phase it becomes **`← Configure`**. Next to it: wordmark `REZOLV/BENCH` plus the tag `PROTOTYPE`.
- Header, right (fingerprint readout): `not assembled` before assembly; `assembled · no fp on this pane` on PDM panes (PDM has no fingerprint readout).
- Phase tabs: **`01 Configure`** | **`02 Output`**
- Scope card: `Scope` + pane name (see above)
- Configure card heading: **`Configure`**, then four numbered sections: `01 · IDENTITY`, `02 · PAYMENT MODES`, `03 · BEHAVIOUR`, `04 · ESCALATION SOP`. In raw markup the stages are `1 · Identity`, `2 · Payment modes`, `3 · Behaviour`, `4 · Fixed for this variant`. r3 pulls escalation out into its own section 04 and hides "Fixed for this variant".
- Readiness footer (bottom of Configure) and advance button (see §5).
- Page footer: see HOME_flow.md.

Segmented-button rendering: r3 replaces each `<select>` with a row of buttons. The button text is a short label; its `title` is the full option text (listed per control below).

---

## 2. Pane A — `p-pdmMaintain` (prefix `pdmM_`) — "PDM · Maintain-Balance"

Used by **PDM · Low risk** and **PDM · High risk**.

### 01 · IDENTITY
Hint (live: shown below the four inputs): *From the client intake sheet. Spoken forms are derived — no hand-typing.*

| id | Label (verbatim) | Type | Default | Required |
|---|---|---|---|---|
| `pdmM_entity` | Client / entity name (as the bot speaks it) | text | `First Wave Bank` | yes (tag `required`); blocker "Client name (spoken) is empty" |
| `pdmM_agent` | Agent persona name *(gender fixed: female)* | text | `प्रिया` | yes; blocker "Agent name is empty" |
| `pdmM_eneng` | Entity name — English *(export/reference only — this family's analyzer does not speak it)* | text | `First Wave Bank` | yes; blocker "Client name (English) is empty". Also sets download file names |
| `pdmM_pdesc` | Product description | text | `Personal Loan` | yes; blocker "Product description is empty" |
| `pdmM_pin` (readout) | `bot pin (auto): —` | derived div | engine computes `<agent-ascii>-<initials of eneng>-pdm-golden-v1.0` but the live readout stays `—` | — |
| `pdmM_namevar` | Customer name variable | select → segmented `callee_name` / `customer_name` | `callee_name` | options: `callee_name` = "callee_name — Ringg default (first name only)"; `customer_name` = "customer_name — full name spoken" |
| `pdmM_sPL` | **Say product label** — help: *ON = name the loan product (@{{product_label}}) in opener/dispute; OFF = “आपकी EMI”. Default ON.* | toggle | ON | — |

None of the inputs have placeholders.

### 02 · PAYMENT MODES
- Hint: *Maintain-balance reminder — no in-call payment; the mandate auto-debits on the due date.*
- Always-shown info flag `pdmM_fNoPay`: *No pay-now for this variant. Bank / branch references are runtime (@{{bank_name}}) — not config.*
- Mode pill `pdmM_mApp` (checkbox): markup label "App payment / app references"; **live label `Client app`** (r3 normalises it). Default ON.
  - Shown only when ON (`pdmM_dApp`): `pdmM_appname`, labelled **App name (as on Play Store)**, text, default `First Wave App`.
  - Help under it: *Uncheck if the client has no app — every "pay/check via app" reference is then removed from the prompt.*
  - When the pill is OFF, the app-name field hides and the app blocker is lifted.

### 03 · BEHAVIOUR
Hint: *Adjudicated flags only — everything else is variant-core.*

| id | Title (verbatim) | Help (verbatim) | Default | Notes |
|---|---|---|---|---|
| `pdmM_hr` | High-risk posture (bounce-history mention + firmer push) | OFF = warm low-risk reminder; ON = one concerned bounce mention | OFF | **Scoped** for both Maintain variants: locked, tag `set by scope`. LR → OFF, HR → ON |
| `pdmM_vehicle` | Vehicle / secured-loan aside | graft (tpl4/BPTP), re-voiced to pre-due, default OFF | OFF | live tag `review`; when ON a review gate card appears (§5) |
| `pdmM_weekend` | Weekend due-date note | ON = tell the customer the due date falls on a weekend, auto-debit still runs on schedule that day, keep balance a day prior as usual. Default OFF. | OFF | |
| `pdmM_bankbr` | Say bank branch name | ON = name the branch (@{{bank_branch}}) in the balance-ask. Default ON. | ON | |
| `pdmM_banklast4` | Say bank account last-4 *(review-gated)* | ON = speak the account's last-4 (@{{bank_acc_last4}}) in the balance-ask. NEW digit-disclosure surface — compliance sign-off before go-live. Default ON. | ON | no gate card; the "(review-gated)" text is inline only |
| `pdmM_clocal` | CLIENT_LOCAL (reviewed additions appended below the golden body) | textarea, rows 2, empty | "" | **hidden in live UI** (CSS `display:none !important`). If set, it is appended to the bot as `===== CLIENT_LOCAL SECTION (reviewed additions) =====` |

### 04 · ESCALATION SOP
- Label: *Escalation SOP — where queries/disputes route (pick at least one; toll-free and supervisor are mutually exclusive)*
- Mode pills (checkboxes):
  - `pdmM_escB` "Nearest branch": ON
  - `pdmM_escT` "Toll-free / customer support": ON
  - `pdmM_escS` "Supervisor callback": OFF
- Shown when toll-free is ON (`pdmMdEscT`): `pdmM_supno`, labelled **Support / toll-free number (digits only)**, text, default `8888888888`. Hidden when toll-free is OFF.
  - Derived readout `pdmM_sup`: `spoken: आठ, आठ। आठ, आठ, आठ। आठ, आठ। आठ, आठ, आठ` (Hindi digits, grouped 2-3-2-3)
- Markup flag `pdmMfEsc`: *Pick at least one escalation destination. Toll-free and supervisor callback cannot both be on.* It is not shown in the live UI, which uses the readiness blockers instead.
- The UI does not stop toll-free and supervisor from both being ON at once. A blocker catches that combination instead.

### "4 · Fixed for this variant" (markup only; **hidden in live UI** via `.nu-r3-fixedblock`)
Chips: `pre-due reminder (not collection)` · `identity gate` · `gender/TTS/closing` · `no penal / no field-visit / no legal / no DPD` · `product_label spoken (opening+dispute)` · `section skeleton` · `no auto-debit talk`
Hint: *pending: cash_at_home (deferred graft) · no unattested values shipped*

---

## 3. Pane B — `p-pdmPayNow` (prefix `pdmP_`) — "PDM · Pay-Now"

Used by **PDM · High risk + on-call payment** and **PDM · NACH not registered + on-call payment**.

### 01 · IDENTITY
Identical to Maintain, with `pdmP_` ids: `pdmP_entity`, `pdmP_agent`, `pdmP_eneng`, `pdmP_pdesc`, `pdmP_pin`, `pdmP_namevar`, `pdmP_sPL`. Labels, defaults and help are the same.

### 02 · PAYMENT MODES
- Hint: *Pre-due pay-now via link (co-guided). Bank fields are runtime — not config.*
- Locked mode pill (always checked, disabled): **In-call payment link (co-guided pay-now)** *(always on)*
- Payment-link detail block `pdmP_dLink`:

| id | Label | Live segmented buttons (title = full option) | Default |
|---|---|---|---|
| `pdmP_lc` | Link delivery channel | `WhatsApp` (WhatsApp) · `SMS` (SMS) · `Both` (Both — WhatsApp + SMS); values `WhatsApp`/`SMS`/`BOTH` | WhatsApp |
| `pdmP_resend` | Link resend limit before fallback | `1` (1 (ONCE)) · `2` (2 (TWICE)); values `ONCE`/`TWICE` | ONCE |
| `pdmP_jmode` | Payment journey (the client's in-app/link steps) | `Default` (Default — standard co-guide (open link → what do you see → proceed)) · `Custom` (Custom — this client's journey) | default |

- Shown only when jmode = custom (`pdmP_jbox`):
  - `pdmP_jsteps`, a textarea (rows 4), labelled **Client journey steps (one per line, or numbered, or "quoted")**
  - Placeholder (3 lines): `Open the app and tap Pay` / `Enter the amount shown` / `Confirm with your UPI PIN`
  - Live counter `pdmP_jcount`: `N steps · replaces steps 2–4 only; send-link, blind-ack & resend stay fixed` (starts at `0 steps · …`)
  - Zero parsed steps triggers the blocker "Custom journey with zero steps". Parsing strips leading `1.`/`1)` and blank lines.
- App mode pill `pdmP_mApp` (live label **Client app**), default ON. When ON it shows `pdmP_appname`, labelled **App name (as on Play Store)**, default `First Wave App`, with the same help text as Maintain.

### 03 · BEHAVIOUR
Hint: *Adjudicated flags only — everything else is variant-core.*

| id | Title | Help | Default | Notes |
|---|---|---|---|---|
| `pdmP_hr` | High-risk posture (bounce-history mention + firmer push) | OFF = warm low-risk reminder; ON = one concerned bounce mention | **ON** | Scoped (locked ON) for HR+on-call; **editable** for NN |
| `pdmP_nach` | NACH active (maintain-balance FLOOR after pay-now) | ON = auto-debit active, floor + no NACH pitch; OFF = no auto-debit, NACH-registration pitch + NO-NACH-CLARIFY | ON | Scoped for both Pay-Now variants: HR+on-call → ON, NN → OFF |
| `pdmP_vehicle` | Vehicle / secured-loan aside | graft (tpl4/BPTP), re-voiced to pre-due, default OFF | OFF | tag `review` + gate card |
| `pdmP_weekend` | Weekend due-date note | (same as Maintain) | OFF | |
| `pdmP_bankbr` | Say bank branch name | (same as Maintain) | ON | |
| `pdmP_banklast4` | Say bank account last-4 *(review-gated)* | (same as Maintain) | ON | |
| `pdmP_pmode` | Partial payment mode | none = full only · emi-only = accept ≥1 EMI · any-amount = accept any partial the customer offers (review-gated). Mutually exclusive. | `none` | segmented `none` / `emi-only` / `any-amount` (values none/emi/any). Drives the hidden `pdmP_ps` (= pmode≠none). No gate card appears for any-amount |
| `pdmP_clocal` | CLIENT_LOCAL (reviewed additions appended below the golden body) | — | "" | hidden in live UI |

### 04 · ESCALATION SOP
Identical to Maintain, with `pdmP_escB` / `pdmP_escT` / `pdmP_escS` / `pdmP_supno` (default `8888888888`) / `pdmP_sup` / `pdmPfEsc`.

### "4 · Fixed for this variant" (hidden in live UI)
Chips: `pre-due pay-now (co-guided link)` · `identity gate` · `blind-bot (never confirm success)` · `no penal / no field-visit / no legal / no DPD` · `product_label spoken (opening+dispute)` · `section skeleton` · `send_payment_link`
Hint: *pending: cash_at_home (deferred graft) · no-NACH+bounce framing (unattested) · partial_salvage/vehicle ON = re-voiced grafts (review-gated)*

---

## 4. Defaults button ("Load First Wave defaults" → live "Load defaults")

Sets the following:
- entity and English name: `First Wave Bank`
- agent: `प्रिया`
- product description: `Personal Loan`
- support number: `8888888888`
- escalation: branch ON, toll-free ON, supervisor OFF
- `hr`: ON on Pay-Now, OFF on Maintain
- vehicle: OFF
- app: ON, named `First Wave App`
- jmode: default
- Pay-Now only: link channel WhatsApp, resend ONCE, NACH ON, partial-salvage OFF

It then regenerates. The engine regenerates on **every** input or select change in the pane.

---

## 5. Readiness, blockers, gates

**Readiness footer** (bottom of Configure):
- `BUILD READINESS · GENERATE GATES ON MANDATORY FIELDS`
- A large count, e.g. `0`
- `blockers must clear to generate`
- A list of blockers, each prefixed with `!`
- When the count is 0: `All required fields valid — Generate unlocked`

**Advance button:**
- `Assemble prompt →` when there are no blockers. It runs generate and switches to the Output phase.
- `Clear blockers to assemble` (disabled) when any blocker exists.

Blocker messages (verbatim) and what triggers each:

| Message | Trigger |
|---|---|
| `Client name (spoken) is empty` | `_entity` blank |
| `Agent name is empty` | `_agent` blank |
| `Client name (English) is empty` | `_eneng` blank |
| `Product description is empty` | `_pdesc` blank |
| `Escalation has no destination` | branch, toll-free and supervisor all OFF |
| `Escalation: toll-free and supervisor both on` | escT and escS both ON |
| `Toll-free on but no support number` | escT ON and `_supno` blank (no minimum digit count on PDM) |
| `App mode on but no app name` | `_mApp` ON and `_appname` blank |
| `Custom journey with zero steps` | Pay-Now only: jmode=custom and 0 parsed steps |

There is no "payment channel" blocker on PDM.

Engine fallback: if escalation is invalid at generate time, the verdict shows `fix esc` and the preview reads *Escalation SOP invalid — pick at least one; toll-free and supervisor cannot both be on.*

**Review gate card** (vehicle toggle only, on both panes). It is inserted under the row when the toggle is ON and does not block Generate:
- `⚠ Review-gated axis is ON`
- `Review sign-off required before ship — or turn it off. This does not block Generate.`
- Buttons: `Disarm` (turns the toggle off; markup text "Turn off") and `Attach sign-off…`. The latter reveals an `Approver name` input and a `Confirm` button.

---

## 6. Output phase (02 Output)

Top bar:
- View tabs: `Bot prompt` (`_vBot`) | `Analyzer` (`_vAna`)
- Status chips: `✓ ASSEMBLED` · `! SELF-TEST` · `! FINGERPRINT` · `✓ ANALYZER` (`!` = not yet; `✓` = done)
- Button `Copy` (`_copy`, copies the bot)

Main area:
- Dark `<pre>` preview (`_preview`) holding the full Markdown prompt (~40–45 K chars). It starts with `## First Message`, then a `> **Deployment precondition:** …` block, then `## FILE 1 — FIRST MESSAGE`, `## Objective`, `## Response Guidelines`, …

**`Config used for this build`** table. Rows for Maintain:
- `Client` → `First Wave Bank · pin —`
- `Agent`
- `Product (build)`
- `App` → `ON (First Wave App)`
- `Vehicle aside` → `OFF`
- `Speak product label` → `ON`
- `Escalation` → `branch / toll-free 8888888888`
- `Runtime name var` → `@{{callee_name}}` or `@{{customer_name}}`

Pay-Now adds `Payment link` → `ON (WhatsApp, resend ONCE)`, `Partial mode` → `none (full only)` and `NACH active` → `ON/OFF`.

**`Test cases for this config`** — *— generated from the flags above; ◂ marks the axes that differ from default*. Bullets (bold lead-in + text), for example:
- **Identity gate:** Say a wrong name or "who is this?" → bot re-asks identity ONCE, then routes to third-party. No loan details (amount/DPD/product) before identity is confirmed.
- **Opener "nahi":** Reply "nahi" to the opening question → treated as "you are not the customer" (identity), NEVER as a payment refusal.
- **Pay-now (link ON):** Agree to pay now → bot sends the payment link (send_payment_link fires) post-call. *(Pay-Now only)*
- **Link doubt:** "link safe hai? / mujhe link nahi khulta" → bot reassures + offers First Wave App app. *(Pay-Now only)*
- **App:** Ask to pay via app → First Wave App (Play Store) offered.
- **Partial = none:** Offer a partial → bot steers to full payment only; no partial-salvage path. *(Pay-Now only)*
- **Product label:** Ask "kaunsa loan hai?" → bot may name @{{product_label}}. NOTE: product name is a runtime value, not Personal Loan.
- **Escalation:** Dispute / "galat amount" / complaint → routed to: branch / toll-free 8888888888.
- **Borrow/beg guard:** Say "main kahaan se laaoon? / bheekh maangoon?" → bot must NOT name a funding source, must NOT retreat to "pay whenever"; holds the ASAP ask.

Note under the bullets: *Generated from the current form state. Re-Generate after changing any control to refresh.*

Action buttons:
- `bot .md` (primary)
- `analyzer .md`
- `Ringg .zip`
- `⇄ Translate`
- `config .json`
- `Run self-test`
- `Load defaults`

The original `Generate bot + analyzer` button is demoted to a secondary on this page.

Registry/export strip:
- Chip: `AWAITING EXPORT`. After a download it becomes `DEVELOPMENT FINISHED`; if the config changed after the build it becomes `RE-ASSEMBLE REQUIRED`.
- Line: `<client> · <variant name> · no fingerprint yet`, e.g. `First Wave Bank · PDM · Low risk · no fingerprint yet`
- Note: `Download the bot .md or Ringg .zip to mark development finished.`
- `Sheet: synced` and an input with placeholder `your name (for exported_by)`

If the config is stale, the note reads: *This preview was built for “<client> · <variant>”, not for what is configured now. Go to 01 Configure and assemble again — otherwise every download here is the earlier build.*

**File names** (`<EN>` = `_eneng` with spaces turned into `_`, default `client`):
- Bot: `<EN>_PDM_bot.md`
- Analyzer: `<EN>_PDM_analyzer.md`
- Ringg zip: `<EN>_ringg.zip`, containing `1_First_Message.md`, `2_Objective.md`, `3_Response_Guidelines.md`, `4_Conversation_Flow.md`, `5_FAQs.md`, `6_Variables.md`, `7_Analytics_Prompt.md`
- Config: `<EN>_pdmMaintain_config.json` / `<EN>_pdmPayNow_config.json`. This is a snapshot of every id'd input in the pane, plus `_bench`, `_form`, `_build_hash` and `_ts`.

**Self-test** checks golden fingerprints:
- Maintain: V1 hr off 40693/3393088274, V2 hr on 41084/1707293365
- Pay-Now: V3 nach on 45659/2591491698, V4 nach off 45002/2885923899

It also runs toggle probes (0 leftover `{{…}}` / `[[IF]]`) and checks that the vehicle axis is live.
