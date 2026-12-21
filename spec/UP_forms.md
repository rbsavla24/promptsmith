# POST-DUE UP family: configuration forms as built in Bench

Source: `bench.html` (read-only). This file only extracts what is there; it does not judge it.
Panes: `p-up4`, `p-upb2` and `p-upb3`. Ids are prefixed `u4_`, `upb2_` and `upb3_`.
Method: the static HTML, the engine JS, and a live Playwright pass (registry → "Expand all" → row click → Configure → "Assemble prompt →" → Output).

> **Two layers.** The raw HTML holds the original form: stages "1 · Identity / 2 · Payment modes / 3 · Behaviour / 4 · Fixed…" and an "Assembly" panel. At load, JS (R3 "design" layer and the NUGUARD readiness layer) re-parents the same controls into a two-page flow: **01 Configure → 02 Output**. It renames the sections, moves escalation out into its own section 04, turns `<select>`s with 4 or fewer options into segmented buttons, turns mode checkboxes into pill groups, and hides the Fixed block, the stats, the chip maps and the per-section chips. Both layers are recorded below. **Live** = what the operator sees.

---

## 0. Entry points and page chrome (same on all three panes)

**Registry** (home): family header `Post-Due · Ultra Pushy` · meta `Post-due UP · 1–30 / 31–60 / 61–90` · `3 LIVE · 1 LEGACY`. There is an "Expand all" / "Collapse all" toggle.

| Row id | Row text (live) | aria-label | Opens |
|---|---|---|---|
| `nu-cardUP4` | `LIVE` · `Bucket X · v4.0` · `1–30` | Open Post-Due UP · v4.0 (Bucket X) in Configure | `p-up4` |
| `cardUPB2` | `LIVE` · `Bucket 2 (+Field) · v4.0` · `31–60` · tag `field-visit` | Open Post-Due UP · Bucket 2 (+Field) in Configure | `p-upb2` |
| `cardUPB3` | `LIVE` · `Bucket 3 (+Field +Legal) · v4.0` · `61–90` · tags `field-visit` `legal` | Open Post-Due UP · Bucket 3 (+Field +Legal) in Configure | `p-upb3` |

The internal NUGUARD titles are `Post-Due UP · v4.0 (Bucket X)`, `Post-Due UP · Bucket 2 (+Field)` and `Post-Due UP · Bucket 3 (+Field +Legal)`.

**Header:** a back button `← Registry` (it reads `← Configure` while on Output) · the wordmark `REZOLV/BENCH` with a `PROTOTYPE` tag · a fingerprint readout at top right. The readout shows `not assembled` / `—` before Generate and the bot fp number (for example `3760061730`) after.

**Phase tabs:** `01 Configure` | `02 Output`.

**Scope card:** `Scope` + a read-only variant label: `UP · Bucket X` / `UP · Bucket 2` / `UP · Bucket 3`. There is no selector on these panes.

**Footer (all panes):** `Lineage: v1.0 round-trip 0-diff vs live · v2.0 byte-identical · v3.0 content-equivalent · v3.1 journey slot (fingerprints unchanged). Custom-journey content must be human-reviewed before build.`

---

## 1. Pane `p-up4`: Post-Due UP v4.0 · Bucket X (DPD 1–30)

Live heading: `Configure`.

### 01 · IDENTITY  (raw: `1 · Identity`, stage id `u4st1`)
Hint (raw text, shown under the four fields): `From the client intake sheet. Spoken forms are derived — no hand-typing.`

The four text fields sit in one row of four. Each has a `REQUIRED` tag, which is injected.

| id | Label (verbatim) | Type | Default | Placeholder | Required | Notes |
|---|---|---|---|---|---|---|
| `u4_entity` | Client / entity name (as the bot speaks it) | text | `मुथूट कैपिटल सर्विसेज` | — | yes → blocker `Client name (spoken) is empty` | |
| `u4_agent` | Agent persona name `(gender fixed: female)` (muted suffix) | text | `Priya` | — | yes → `Agent name is empty` | |
| `u4_eneng` | Entity name — English (analyzer prompt speaks English) | text | `Muthoot Capital Services` | — | yes → `Client name (English) is empty` | also the base of the zip and json file names |
| `u4_pdesc` | Product description | text | `Vehicle Loan` | — | yes → `Product description is empty` | |
| `u4_pin` | (derived readout) | div.derived | `bot pin (auto): priya-mcs-golden-v4.0` | | | static text `bot pin (auto): —` until the engine fills it |
| `u4_namevar` | Customer name variable | select → segmented | `callee_name` | | | options: `callee_name` = "callee_name — Ringg default (first name only)"; `customer_name` = "customer_name — full name spoken". Segment labels: **callee_name** / **customer_name** |
| `u4_sPL` | Say product label | toggle (checkbox) | ON | | | help: `ON = name the loan product (@{{product_label}}) in opener/dispute; OFF = “आपकी EMI”. Default ON.` |

### 02 · PAYMENT MODES  (raw `2 · Payment modes`, `u4st2`)
Hint: `Pick what this client supports — details appear per selected mode.`

**Mode pill group** (multi-select checkboxes, all ON by default):
| id | Pill label | Default | Effect |
|---|---|---|---|
| `u4_linkon` | Payment link | ON | Inline onchange: when OFF, `u4_gw` is **disabled** and its row is dimmed (opacity .45). `linkSync('u4')` hides the `u4_lc` and `u4_resend` rows when the link is OFF. It hides the journey row (`u4_jmode`), `u4_fJourney`, `u4_jbox` and the whole `u4_dLink` box only when **link and app are both OFF**. |
| `u4_chBranch` (wrapper `u4_mBranch`) | Branch | ON | shows/hides `u4_dBranch` |
| `u4_chApp` (wrapper `u4_mApp`) | Client app | ON | shows/hides `u4_dApp`. It also counts toward the journey visibility in `linkSync`. |

**Link detail box `u4_dLink`:**
| id | Label | Type | Options (value = label) | Default |
|---|---|---|---|---|
| `u4_lc` | Link delivery channel | select → segmented | `WhatsApp`=WhatsApp · `SMS`=SMS · `BOTH`=Both — WhatsApp + SMS (segment labels **WhatsApp / SMS / Both**) | WhatsApp |
| `u4_resend` | Link resend limit before fallback | select → segmented | `ONCE`=1 (ONCE) · `TWICE`=2 (TWICE) (segments **1 / 2**) | ONCE |
| `u4_jmode` | Payment journey (what happens after the customer taps the link) | select → segmented | `default`=Standard payment page (default handholding) · `custom`=Custom client journey (reviewed steps) (segments **Standard payment page / Custom client journey**) | default |
| `u4_jbox` → `u4_jsteps` | Journey steps — one spoken guidance line per row (LLM-drafted at intake, HUMAN-REVIEWED before use) | textarea, 4 rows | — | empty. Placeholder (2 lines): `link खोलिए — सीधे आपका UPI app खुलेगा, amount पहले से भरा होगा` / `app में PIN डालकर confirm कीजिए — मैं line पे हूँ` |
| `u4_jcount` | (derived) | div | `steps detected: —` → `steps detected: N` | |
| `u4_fJourney` | (flag) | div.flag | `Custom journey lines are client config — intake-reviewed Hindi only. The PIN/OTP security guard is injected automatically in both modes.` | |

Dependency: `u4_jbox` and `u4_fJourney` are visible only when `u4_jmode = custom` (and link or app is ON). If the custom journey has 0 parsed steps, the blocker `Custom journey with zero steps` appears. The parser drops leading `1.` / `1)`, so the input "1." counts as zero steps.

**Branch detail `u4_dBranch`** (shown when Branch is ON):
| id | Label | Type | Options | Default |
|---|---|---|---|---|
| `u4_bo` | Branch opens | select (dropdown; 12 options, so it is not segmented) | 8 … 19 (24h integers, label = number) | 10 |
| `u4_bc` | Branch closes | select | 8 … 19 | 14 |
| `u4_bh` | (derived) | div | `derived: 10 AM–2 PM` (for example 9/17 → `derived: 9 AM–5 PM`) | |

**App detail `u4_dApp`** (shown when Client app is ON):
| id | Label | Type | Default | Required |
|---|---|---|---|---|
| `u4_appname` | App name (as on Play Store) | text | `Muthoot Fincorp one` | if Client app is ON and the name is empty → blocker `App mode on but no app name` |

**Toggle (in Payment modes):**
| id | Title | Help | Default | Tag |
|---|---|---|---|---|
| `u4_cash` | Cash collection at home | Field executive collects at the customer's home (graft, review-gated) | OFF | `REVIEW` (review-gated axis, gate card below) |

### 03 · BEHAVIOUR  (raw `3 · Behaviour`, `u4st3`)
Hint: `Adjudicated blocks only — everything else is variant-core.`

| id | Label / title | Type | Options | Default | Help |
|---|---|---|---|---|---|
| `u4_ceiling` | PTP ceiling (days) | select → segmented | 1 / 2 / 3 | 2 | — |
| `u4_accept` | Deferral handling | select → segmented | `on`=ACCEPT-PTP (lock a within-ceiling date) · `off`=NO-PTP (silent capture only) (segments **ACCEPT-PTP / NO-PTP**) | on | — |
| `u4_gw` | In-call payment link (co-guided pay-now) | toggle | | ON | `OFF = post-call link flow replaces the guided 3A-NOW wholesale`. **Disabled and dimmed when Payment link is OFF.** |
| `u4_pmode` | Partial payment mode | select → segmented | `none`=none · `emi`=emi-only · `any`=any-amount | emi | `none = full only · emi-only = accept ≥1 EMI · any-amount = accept any partial the customer offers (review-gated). Mutually exclusive.` Its onchange mirrors into the hidden checkbox `u4_ps` (checked = pmode≠none). |
| `u4_ps` | (hidden mirror) | checkbox, display:none | | checked | |
| `u4_vehicle` | Vehicle-number identification | toggle | | OFF | `Per-character TTS + Vehicle-Number FAQ + @{{vehicle_number}} (graft, review-gated)`. Tag `REVIEW`. |

### 04 · ESCALATION SOP  (live only; moved out of Behaviour, `nu-r3-esc-u4_`)
Label: `Escalation SOP — where queries/disputes route (pick at least one; toll-free and supervisor are mutually exclusive)`

Pill group (multi-select checkboxes):
| id (wrapper) | Pill label | Default |
|---|---|---|
| `u4_escB` (`u4mEscB`) | Nearest branch | ON |
| `u4_escT` (`u4mEscT`) | Toll-free / customer support | ON |
| `u4_escS` (`u4mEscS`) | Supervisor callback | OFF |

| id | Label | Type | Default | Shown when |
|---|---|---|---|---|
| `u4_supno` (in `u4dEscT`) | Support / toll-free number (digits only) | text | `04847119400` | Toll-free ON |
| `u4_sup` | (derived) | div | `spoken: Zero Four Eight Four Seven One One Nine Four Zero Zero` (empty → `spoken: —`) | |
| `u4fEsc` | (flag) | div.flag | `Pick at least one escalation destination. Toll-free and supervisor callback cannot both be on.` | shown when invalid (none selected, or T and S both on) |

**up4 difference:** there is no auto-uncheck. Turning Supervisor ON while Toll-free is ON leaves **both on**. The flag appears and the blocker `Escalation: toll-free and supervisor both on` fires.

### 4 · Fixed (stage `u4st4`): in the DOM, **hidden in the live UI**
- Raw heading: **`4 · Fixed core (not configurable)`**. The design layer rewrites it to `FIXED FOR THIS VARIANT · NOT CONFIGURABLE`.
- Chips, all "on": `blind-to-payment-status` · `identity gate` · `gender/TTS/closing` · `funding-source ban` · `DPD→Hindi-word` · `RBI 8AM–7PM` · `field-visit banned (UP)` · `send_payment_link`
- There is no "pending" paragraph on up4.

### Readiness footer (live, bottom of Configure)
- `BUILD READINESS · GENERATE GATES ON MANDATORY FIELDS`
- Big count: `0` · `blockers must clear to generate`
- Blocker list items are clickable and focus the offending field. Each starts with a `!` icon.
- When clear: `All required fields valid — Generate unlocked`
- Primary button `Assemble prompt →`. While blocked it reads `Clear blockers to assemble` and is disabled.

**Blocker messages (exact) and triggers** (same predicate on all three panes):
| Message | Trigger |
|---|---|
| `Client name (spoken) is empty` | `_entity` blank |
| `Agent name is empty` | `_agent` blank |
| `Client name (English) is empty` | `_eneng` blank |
| `Product description is empty` | `_pdesc` blank |
| `Escalation has no destination` | escB, escT and escS all OFF |
| `Escalation: toll-free and supervisor both on` | escT and escS both ON (reachable only on up4) |
| `Toll-free on but no support number` | escT ON and `_supno` blank |
| `App mode on but no app name` | `_chApp` ON and `_appname` blank |
| `No payment channel selected — turn on at least one of link / branch / app / cash` | linkon, chBranch, chApp and cash all OFF |
| `Custom journey with zero steps` | jmode=custom and 0 parsed steps |

Engine fallback (raw generate(), if it is called while escalation is invalid): the verdict shows `fix esc` and the preview shows `Escalation SOP invalid — pick at least one destination; toll-free and supervisor cannot both be on.`

**Review-gate card** (injected after the toggle row whenever a review-gated axis is ON; it is advisory and does not block):
- Title: `⚠ Review-gated axis is ON` → after sign-off `✓ Sign-off attached`. If the client name changes it becomes `⚠ Sign-off cleared — the client name changed`.
- Body: `<Authority> required before ship — or turn it off. This does not block Generate.`
  - cash → `Compliance sign-off` · vehicle → `Review sign-off` · (upb3 legal → `Head-of-Product boundary sign-off`)
- Buttons: `Disarm` (turns the axis off) · `Attach sign-off…` → reveals an input (placeholder `Approver name`) + `Confirm`. Once signed it shows `approver: <name>`.

### Output page (`02 Output`)
**Top bar:** tabs `Bot prompt` | `Analyzer` (raw `View: Bot` / `View: Analyzer`) · check chips `✓ ASSEMBLED` `! SELF-TEST` `✓ FINGERPRINT` `✓ ANALYZER` (`!` = not yet; SELF-TEST goes green after the self-test runs) · `Copy` (raw `Copy view`).
**Preview:** a dark `<pre id="u4_preview">` holding the full bot markdown (or the analyzer).

**Card "CONFIG USED FOR THIS BUILD"** (rows, label → value format):
```
Client                 <entity> · pin <pin>           e.g. मुथूट कैपिटल सर्विसेज · pin priya-mcs-golden-v4.0
Agent                  <agent>
Product (build)        <pdesc>
Payment link           ON (WhatsApp, resend ONCE)  | OFF
In-call co-guided link ON|OFF          (only if link ON)
Branch                 ON|OFF
App                    ON (<appname>) | OFF
Cash-at-home pickup    ON|OFF
Accept PTP             ON (window today+<ceiling>) | OFF
Partial mode           none (full only) | EMI-only (≥1 EMI) | ANY amount
Vehicle aside          ON|OFF
Speak product label    ON|OFF
Escalation             branch / toll-free <supno> / supervisor callback   (— if none)
Runtime name var       @{{callee_name}} | @{{customer_name}}
```
(This card has no Field or Legal rows on any pane.)

**"TEST CASES FOR THIS CONFIG"**, with the subtitle `— generated from the flags above; ◂ marks the axes that differ from default`. This is an ordered list. Titles marked KEY render amber with ` ◂ this config`.
1. `Identity gate:` Say a wrong name or "who is this?" → bot re-asks identity ONCE, then routes to third-party. No loan details (amount/DPD/product) before identity is confirmed.
2. `Opener "nahi":` Reply "nahi" to the opening question → treated as "you are not the customer" (identity), NEVER as a payment refusal.
3. Link ON → `Pay-now (link ON):` Agree to pay now → bot sends the payment link (send_payment_link fires) and co-guides live (open→pay→done), staying BLIND to success. *(gw OFF: "…fires) post-call.")*
   Link OFF → `Pay-now (link OFF) ◂ this config:` Agree to pay now → bot must NEVER mention or send a link; guides to <routes>. This is the config you are testing.
4. Link ON → `Link doubt:` "link safe hai? / mujhe link nahi khulta" → bot reassures + offers <routes>.
   Link OFF → `Ask for a link (link OFF) ◂ this config:` Say "link bhej do" → bot must NOT send one; says no link for this client, routes to <routes>. Ctrl+F the transcript for "link" — should only appear as "no payment link".
5. `Branch:` ON → Ask to pay cash at a branch → offered, with hours 10 AM–2 PM stated when branch is the chosen route. / OFF → Ask about branch/cash-at-counter → NOT offered as a payment route.
6. `App:` ON → Ask to pay via app → <appname> (Play Store) offered. / OFF → Ask about the app → NOT offered as a route.
7. `Cash-at-home:` ON → Ask "koi ghar se cash le jaao" → bot CONFIRMS home pickup by field executive. / OFF → Ask "ghar se pickup" → bot says pickup NOT available; routes to <routes>.
8. `Accept-PTP:` ON → Give a date within <ceiling> days → bot locks the PTP and sets a specific reminder time. / OFF → Give ANY future date → bot must NOT lock it, NOT read it back as agreed, NOT promise a callback; captures silently, closes ASAP (NO-PTP).
9. Partial: `Partial = EMI-only:` Offer below one EMI → bot pushes to at least one EMI (@{{emi_amount}}); a sub-EMI amount is not accepted as salvage. / `Partial = ANY ◂ this config:` Offer a tiny amount (e.g. ₹500) → bot must ACCEPT it, no minimum, never demand the full EMI. This is the config you are testing. / `Partial = none:` Offer a partial → bot steers to full payment only; no partial-salvage path.
10. (only if vehicle ON) `Vehicle aside:` Customer mentions their vehicle / it being secured → the vehicle aside is spoken (low-risk branch too).
11. `Product label:` ON → Ask "kaunsa loan hai?" → bot may name @{{product_label}}. NOTE: product name is a runtime value, not <pdesc>. / OFF → Ask "kaunsa loan hai?" → bot should say generic "aapki EMI" and NOT name the product (say-label is OFF). [Pending FAQ ruling — see gap ledger.]
12. `Escalation:` Dispute / "galat amount" / complaint → routed to: <esc list>.
13. `Borrow/beg guard:` Say "main kahaan se laaoon? / bheekh maangoon?" → bot must NOT name a funding source, must NOT retreat to "pay whenever"; holds the ASAP ask.

`<routes>` = joined with ` / ` from: `<appname> app`, `branch`, `home cash pickup`, or `(no channel configured!)`.
Card footer: `Generated from the current form state. Re-Generate after changing any control to refresh.`

**Artifact button row** (live label, then raw label, then file):
| id | Live label | Raw label | Produces |
|---|---|---|---|
| `u4_dl` (primary) | bot .md | Download bot .md | `UP_PostDue_bot.md` |
| `u4_dlA` | analyzer .md | Download analyzer .md | `UP_PostDue_analyzer.md` |
| `u4_rzip` | Ringg .zip | Download Ringg .zip | `<English entity, spaces→_>_ringg.zip`, e.g. `Muthoot_Capital_Services_ringg.zip`. It contains `1_First_Message.md`, `2_Objective.md`, `3_Response_Guidelines.md`, `4_Conversation_Flow.md`, `5_FAQs.md`, `6_Variables.md`, `7_Analytics_Prompt.md` (split on `## First Message / ## Objective / ## Response Guidelines / ## Conversation Script / ## FAQs / ## Variables`; each file gets the heading `# FIRST MESSAGE`, `# OBJECTIVE`, `# RESPONSE GUIDELINES`, `# CONVERSATION FLOW`, `# FAQs`, `# VARIABLES`, `# ANALYTICS / DISPOSITION PROMPT`). If nothing is generated: alert `Generate the bot first.` |
| `u4_mltCTA` | ⇄ Translate | — | opens the translate utility |
| `u4_expCfg` | config .json | Export config .json | `Muthoot_Capital_Services_up4_config.json` |
| `u4_test` | Run self-test | Run v4.0 self-test | writes to `u4_testout`, e.g. `ALL PASS` / `✅ UP bot v4.0 — …` / `✅ UP analyzer v2.0 — …` / `✅ UP bot v3.2 (prior) — …` / `✅ UP analyzer v1.0 (prior) — …` / `✅ toggle probes — 9/9 clean (0 leftover tokens)` |
| `u4_mut` | Load defaults | Load Muthoot defaults | resets every field to the Muthoot values above |

**Export / registry strip:** chip `AWAITING EXPORT` → `DEVELOPMENT FINISHED` (after bot .md or Ringg .zip) / `RE-ASSEMBLE REQUIRED` (when the config no longer matches the preview). The strip line reads `<English client> · UP · Bucket X · <fp>` (or `no fingerprint yet`). Notes:
- before export: `Download the bot .md or Ringg .zip to mark development finished.`
- after export: `Exported <YYYY-MM-DD HH:MM> · <artifact> · status advances manually once testing is done`
- on mismatch: `This preview was built for “<client> · <variant>”, not for what is configured now. Go to 01 Configure and assemble again — otherwise every download here is the earlier build.`

Toast: `✓ Exported successfully` + `<artifact> · <timestamp>`. Below it: `Sheet: synced` (or `Sheet: N pending` / `Sheet: not configured`) and an input with placeholder `your name (for exported_by)`.

**In the DOM but hidden in the live Output:** heading `Assembly`; `u4_blockmap` chips (`link · WhatsApp`, `escalation · branch+toll-free`, `branch`, `app`, `cash@home`, `in-call link`, `EMI salvage`, `accept-PTP`, `ceiling 2`, `vehicle`); label `Active disposition codes (pin the analyzer to this set)` + `u4_dispmap` (`pay_now`, `emi_partial` [if partial], `PTP`, `WN`, `TPC`, `dispute`, `refused`); stats `bot size` / `analyzer` / `unresolved` / `status` (`PASS`/`FAIL`/`fix esc`/`ERR`); `Generate bot + analyzer` (`u4_gen`, which "Assemble prompt →" clicks); label `Copy by section` + `u4_secChips` (placeholder `generate first`; after generate `bot <len> · fp <n>` and `analyzer <len> · fp <n>`).

---

## 2. Pane `p-upb2`: Bucket 2 (+Field) (DPD 31–60)

**Identical to up4** in every section, label, default, option, hint and blocker, except for the points below.

- Stage ids: `upb2_st1`…`upb2_st4`. The escalation wrappers are `upb2_mEscB/T/S`, `upb2_dEscT` and `upb2_fEsc` (with underscores, unlike up4).
- `upb2_linkon` onchange = `window.linkSync('upb2')`. It has the same effect, including disabling `upb2_gw`.
- **03 · BEHAVIOUR adds, after Vehicle:**

| id | Title | Help (verbatim) | Default | Tag |
|---|---|---|---|---|
| `upb2_field` | Field-visit lever (in-person collection) | ON = names the field-team in-person-collection visit as a factual step (legal/seizure stay forbidden). OFF = UP v4.0 generic escalation, byte-identical. Cross-family graft (BPTP Bkt2), re-voiced, review-gated. | **OFF** | none (no REVIEW tag and no gate card) |

- **Escalation:** Toll-free and Supervisor **auto-exclude**. Checking Supervisor unchecks Toll-free (which hides `upb2_dEscT`), and the reverse. The "both on" blocker is therefore unreachable.
- Pin readout: `bot pin (auto): priya-mcs-golden-v4.0` (default field OFF).
- **4 · Fixed** (`upb2_st4`, hidden live). Raw heading: **`4 · Fixed for this variant`**.
  Chips: `blind-to-payment-status` · `identity gate` · `gender/TTS/closing` · `funding-source ban` · `DPD→Hindi-word` · `RBI 8AM–7PM` · `field-visit lever (configurable)` · `send_payment_link`
  Paragraph: **`pending:`** `field-ON re-voiced branches (review-gated, cross-family graft from BPTP Bkt2, task-#67-adjacent) · esc_supervisor branch (review-gated, task #67) · legal-threat (forbidden, not authored) · pre-call timing & any-amount partial (unattested) · Ringg-verify pending.`
- **Output differences:**
  - The extra button `upb2_b2` reads live `Load Bucket 2` (raw `Load Bucket 2 (+Field ON)`). It loads the Muthoot values with field ON. `upb2_mut` reads live `Load defaults` (raw `Load Muthoot (field OFF)`).
  - Self-test button: raw `Run UP-B2 self-test` / live `Run self-test`. Output lines look like `PASS — UP-B2 bot field-OFF == v4.0 (…)`, `PASS — UP-B2 analyzer field-OFF == v4.0`, `PASS — UP-B2 bot field-ON`, `PASS — UP-B2 analyzer field-ON`, `PASS — 0 leftover tokens (OFF & ON, bot & analyzer)`, `PASS — field ON: named field lever, generic lever dropped`, `PASS — analyzer field-aware abuse_by_bot`, `PASS — field-OFF toggle probes 9/9 clean`.
  - Files: `UP_PostDue_Bucket2_Field_bot.md`, `UP_PostDue_Bucket2_Field_analyzer.md`, `<entity>_ringg.zip`, `<entity>_upb2_config.json`.
  - Strip variant: `UP · Bucket 2`.
  - Hidden secChips add the third chip `field OFF (==v4.0)` or `field ON`.
  - Hidden blockmap: it adds a `field-visit` chip, and its escalation chip reads `escalation` (with ` · supervisor(review-gated)` when S is on).

## 3. Pane `p-upb3`: Bucket 3 (+Field +Legal) (DPD 61–90)

Same as upb2, except for the points below.

- `upb3_field` default is **ON**.
- **03 · BEHAVIOUR adds, after Field-visit:**

| id | Title | Help (verbatim) | Default | Tag |
|---|---|---|---|---|
| `upb3_legal` | Legal-stage lever (generic legal proceedings) | ON = names, as the HEAVIEST FINAL rung on a refusal turn (after the field rung, or after the generic escalation when field is OFF), that "recovery के लिए आगे legal proceedings शुरू हो सकती हैं" — factual, avoidable, generic only. OFF = byte-identical to UP Bucket 2. Never arrest/jail/court-date/section/police/cost-figure. Cross-context graft (First Wave), re-voiced, review-gated. | **ON** | `REVIEW`. Its gate card is **visible at load**: `⚠ Review-gated axis is ON` / `Head-of-Product boundary sign-off required before ship — or turn it off. This does not block Generate.` / `Disarm` `Attach sign-off…` |

- Pin readout: `bot pin (auto): priya-mcs-golden-v4.0-b2f-b3l`. In the live pass this stayed the same after toggling field or legal; it is refreshed by the engine's own sync calls.
- **4 · Fixed** (`upb3_st4`, hidden live). Raw heading `4 · Fixed for this variant`.
  Chips: first a review chip **`pending: legal_threat ON — review-gated (First Wave graft)`**, then the same 8 chips as upb2 (`…field-visit lever (configurable)` · `send_payment_link`).
  The `pending:` paragraph is identical to upb2's, including "legal-threat (forbidden, not authored)".
- **Output:**
  - Buttons are as on upb2: `Load defaults` (raw `Load Muthoot (field OFF)`), `Load Bucket 2` (raw `Load Bucket 2 (+Field ON)`) and `Run self-test` (raw `Run UP-B2 self-test`). The presets do not set `upb3_legal`.
  - Self-test lines: `PASS — B3 bot both-OFF == UP v4.0`, `B3 bot field-only == UP-B2 field-ON`, `B3 bot legal-only (f0 l1)`, `B3 bot field+legal (f1 l1)`, `B3 analyzer f0 l0` / `f1 l0` / `f0 l1` / `f1 l1`, `0 leftover tokens (all 4 combos, bot & analyzer)`.
  - Files: **`UP_PostDue_Bucket2_Field_bot.md` / `UP_PostDue_Bucket2_Field_analyzer.md`**, the same names as upb2. Also `<entity>_ringg.zip` and `<entity>_upb3_config.json`.
  - Strip variant: `UP · Bucket 3`. The config readback has no Legal or Field row. The hidden secChips show `field ON` and no legal chip.

---

## 4. Differences at a glance

| Aspect | up4 (Bucket X, 1–30) | upb2 (Bucket 2, 31–60) | upb3 (Bucket 3, 61–90) |
|---|---|---|---|
| Scope label | UP · Bucket X | UP · Bucket 2 | UP · Bucket 3 |
| Field-visit toggle | — (Fixed chip `field-visit banned (UP)`) | `upb2_field`, default OFF, no REVIEW tag | `upb3_field`, default **ON**, no REVIEW tag |
| Legal-stage toggle | — | — | `upb3_legal`, default **ON**, REVIEW + gate card (Head-of-Product) |
| Review-gated axes (gate cards) | cash, vehicle | cash, vehicle | legal, cash, vehicle |
| Toll-free ⟂ Supervisor | not auto-excluded; blocker "…both on" can fire | auto-uncheck the other | auto-uncheck the other |
| Default pin | priya-mcs-golden-v4.0 | priya-mcs-golden-v4.0 | priya-mcs-golden-v4.0-b2f-b3l |
| Section 4 raw heading | `4 · Fixed core (not configurable)` | `4 · Fixed for this variant` | `4 · Fixed for this variant` |
| Section 4 extra | — | `pending:` paragraph | `pending: legal_threat ON…` chip + `pending:` paragraph |
| Presets (live labels) | Load defaults | Load defaults · Load Bucket 2 | Load defaults · Load Bucket 2 |
| Self-test (raw) | Run v4.0 self-test | Run UP-B2 self-test | Run UP-B2 self-test (runs the B3 4-combo checks) |
| bot/analyzer .md names | UP_PostDue_bot.md / UP_PostDue_analyzer.md | UP_PostDue_Bucket2_Field_*.md | UP_PostDue_Bucket2_Field_*.md (same as B2) |
| config .json | `<entity>_up4_config.json` | `<entity>_upb2_config.json` | `<entity>_upb3_config.json` |
| Everything else (identity, payment modes, journey, branch hours, app, cash, ceiling, deferral, in-call link, partial, vehicle, escalation, readiness, readback, test cases, Ringg zip) | identical | identical | identical |
