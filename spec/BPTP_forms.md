# BPTP (Broken Promise To Pay) — Post-Due configuration form (extracted)

Source: `bench.html` pane `#p-buildbptp` (ids prefixed `bx_`). Extracted from the static markup (lines ~1489–1590) **and** the live DOM in Chromium after the v9.11/v9.12 reskin scripts had run. The live layout is what operators see. Labels are verbatim. Where the reskin re-labels something, both strings are given.

Entry points (registry rows, Bot registry):

| Card id | Row label | Family | DPD | Flags chips | Sets `bx_variant` |
|---|---|---|---|---|---|
| `cardBPTP` | BPTP Ultra Pushy · Bucket X | BPTP | 1–30 | `none` | `bx` |
| `cardBPTP2v2` | BPTP Ultra Pushy · Bucket 2 (+Field) · v2.0 | BPTP | 31–60 | `field-visit` | `b2v2` |
| `cardBPTP3` | BPTP Ultra Pushy · Bucket 3 (+Field +Legal) · v3.0 | BPTP | 61–90 | `field-visit` `legal` | `b3` |

All three open the **same form**. The variant is the only difference at entry.

Page chrome: a phase switch `01 Configure` / `02 Output`. Configure has a left rail of sections and a readiness rail. At the bottom is the button **`Assemble prompt →`** (when blocked: **`Clear blockers to assemble`**, disabled).

---

## 0 · Scope (card above the sections)

- Heading: **Scope**, with readout `BPTP`.
- Row **Variant**: `<select id="bx_variant">` (original label "Variant", hidden in the reskin), rendered as segmented buttons.

| value | option label (select) | segmented button label |
|---|---|---|
| `bx` | BPTP Ultra Pushy · Bucket X (DPD 1–30) | Bucket X |
| `b2v2` | BPTP Ultra Pushy · Bucket 2 (+Field) · v2.0 (DPD 31–60) | Bucket 2 (+Field) · v2.0 |
| `b3` | BPTP Ultra Pushy · Bucket 3 (+Field +Legal) (DPD 61–90) | Bucket 3 (+Field +Legal) |

- Default `bx`. When opened from a registry card, the segment is **locked**: only the chosen bucket shows, it is disabled, and it carries the tag **`set by scope`**.
- Changing the variant only changes the bot pin, the registry strip, and which template renders (see §6). **It does not show or hide any form control.**

Section headings: the static h2 is shown first, then the live reskin h2.
1. "1 · Identity" → **01 · IDENTITY**
2. "2 · Payment modes" → **02 · PAYMENT MODES**
3. "3 · Behaviour" → **03 · BEHAVIOUR**
4. (Escalation block moved out of Behaviour) → **04 · ESCALATION SOP**
5. "4 · Fixed for this variant" → **FIXED FOR THIS VARIANT · NOT CONFIGURABLE**. This block is **hidden** (`display:none !important`) in the live UI.

---

## 1 · Identity (`bx_st1`)

Hint: *From the client intake sheet. Spoken forms are derived — no hand-typing.*

| id | Label (verbatim) | Type | Default | Placeholder | Required |
|---|---|---|---|---|---|
| `bx_entity` | Client / entity name (as the bot speaks it) | text | "" | `e.g. First Wave Bank` | **required** (tag) |
| `bx_agent` | Agent persona name *(gender fixed: female)* | text | `Priya` | — | **required** |
| `bx_eneng` | Entity name — English *(export/reference only — this family's analyzer does not speak it)* | text | "" | `e.g. First Wave Bank` | **required** |
| `bx_pdesc` | Product description | text | "" | `e.g. Loan` | **required** |
| `bx_pinDerived` | derived readout: `bot pin (auto): <pin>` | readout | `—` | — | — |
| `bx_namevar` | Customer name variable | select → segmented | `callee_name` | — | — |
| `bx_sPL` | **Say product label** — help: *ON = name the loan product (@{{product_label}}) in opener/dispute; OFF = “आपकी EMI”. Default ON.* | toggle | ON | — | — |

`bx_namevar` options: `callee_name` = "callee_name — Ringg default (first name only)"; `customer_name` = "customer_name — full name spoken". The segmented buttons read `callee_name` / `customer_name`.

Bot pin format: `<agent lower>-<entity initials lower>-<golden>`, e.g. `priya-fwb-bptpbx-golden-v2.0`. Before an entity is typed it reads `priya-c-…`. The golden part depends on the variant:
- bx → `bptpbx-golden-v2.0`
- b2v2 → `bptpb2f-golden-v2.0`
- b3 → `bptpb3-golden-v3.0`

Readiness labels for identity (blocker list): `Client name (spoken)`, `Agent name`, `Client name (English)`, `Product description`. Each produces a blocker of the form "`<label> is empty`".

---

## 2 · Payment modes (`bx_st2`)

Hint: *Pick what this client supports — details appear per selected mode.*

Mode chips (checkboxes styled as pills, `.mode.on` when checked):

| id | Label | Default |
|---|---|---|
| `bx_linkon` | Payment link | ON |
| `bx_chBranch` (chip `bx_mBranch`) | Branch | ON |
| `bx_chApp` (chip `bx_mApp`) | Client app | ON |

### Link detail `bx_dLink`

Shown when link ON **or** app ON (`linkSync`).

| id | Label | Type | Options (value = label → segment label) | Default | Visible when |
|---|---|---|---|---|---|
| `bx_lc` | Link delivery channel | select → seg | `SMS`=SMS→SMS · `WhatsApp`=WhatsApp→WhatsApp · `BOTH`=Both — WhatsApp + SMS→Both | **SMS** | link ON |
| `bx_resend` | Link resend limit before fallback | select → seg | `ONCE`=1 (ONCE)→1 · `TWICE`=2 (TWICE)→2 | ONCE | link ON |
| `bx_jmode` | Payment journey (what happens after the customer taps the link) | select → seg | `default`=Standard payment page (default handholding)→Standard payment page · `custom`=Custom client journey (reviewed steps)→Custom client journey | default | link ON or app ON |
| `bx_jsteps` (in `bx_jbox`) | Journey steps — one spoken guidance line per row (LLM-drafted at intake, HUMAN-REVIEWED before use) | textarea, 4 rows | — | "" | `bx_jmode=custom` (and link or app ON) |
| `bx_jcount` | readout `steps detected: —` / `steps detected: N` | readout | | | with jsteps |

- `bx_jsteps` placeholder: `link खोलिए — सीधे आपका UPI app खुलेगा, amount पहले से भरा होगा` ⏎ `app में PIN डालकर confirm कीजिए — मैं line पे हूँ`
- Static note (always, inside link detail): *confirmation SMS + language-lock vocab always stay SMS (delivery channel only)*
- Flag `bx_fJourney` (shown when `custom`): *Custom journey lines are client config — intake-reviewed Hindi only. The PIN/OTP security guard is injected automatically in both modes.*
- Link OFF also **disables and dims** `bx_gw` (the In-call payment link toggle in Behaviour).

### Branch detail `bx_dBranch` (shown when Branch ON)

| id | Label | Options | Default |
|---|---|---|---|
| `bx_bo` | Branch opens | 8 AM, 9 AM, 10 AM, 11 AM, 12 PM, 1 PM (values 8–13) | **10 AM** |
| `bx_bc` | Branch closes | 12 PM, 1 PM, 2 PM, 3 PM, 4 PM, 5 PM, 6 PM, 7 PM (values 12–19) | **2 PM** |

Readout `bx_bhDerived`: `derived: 10 AM–2 PM · सुबह दस से दोपहर दो बजे · 10–2`

### App detail `bx_dApp` (shown when Client app ON)

| id | Label | Type | Placeholder |
|---|---|---|---|
| `bx_appname` | App name (as on Play Store) | text | `e.g. First Wave` |

Required when app ON (blocker "App mode on but no app name").

---

## 3 · Behaviour (`bx_st3`)

Hint: *Adjudicated blocks only — everything else is variant-core.*

The order below is the live order. **Every control here is visible on all three variants.** No control is hidden by variant.

| # | id | Title (`.t`) | Help (`.d`) verbatim | Type | Options | Default | Notes |
|---|---|---|---|---|---|---|---|
| 1 | `bx_fieldvisit` | Field-visit escalation lever (Bucket 2 only) | ON = named field-team in-person-collection visit (factual, never a threat); OFF = Bucket X generic lever | toggle | | **ON** | Used only by b2v2 and b3. Inert on bx. |
| 2 | `bx_legal` | Legal-proceedings escalation lever (Bucket 3) `REVIEW` tag | ON = may name "legal proceedings for recovery" as the heaviest factual, avoidable rung on refusal turns (never arrest / court / section / police / cost; never a threat or opener); OFF = no legal language | toggle | | **ON** | Used only by b3 (bot + analyzer). Inert on bx/b2v2. Hot axis → gate card. |
| 3 | `bx_cashhome` | Cash-at-home pickup `REVIEW` | ON = customer may request field-executive home cash pickup (independent of the branch and field-visit levers); OFF = no home pickup. All BPTP buckets (X / 2 / 3). | toggle | | OFF | Hot axis. Counts as a payment channel for the "no channel" blocker. |
| — | `bx_fB2` | flag (hidden in live UI) | Bucket 2 (+Field): DPD band 1–90, field-visit lever default ON. Cash-at-home pickup is an independent, configurable facility (attested per client ruling 17-Aug-2026). | flag | | hidden | never shown |
| 4 | `bx_accept` | Deferral handling | — | select → seg | `on`=ACCEPT-PTP (lock a within-ceiling date)→ACCEPT-PTP · `off`=NO-PTP (silent capture only)→NO-PTP | **on** | |
| 5 | `bx_ceiling` | PTP ceiling (days) | hard cap on how far out a promise-to-pay may be locked | select → seg | `1`,`2`,`3` | **2** | Stays visible when NO-PTP is chosen. |
| 6 | `bx_gw` | In-call payment link (co-guided pay-now) | OFF = post-call link flow replaces the guided 3A-NOW wholesale | toggle | | ON | Disabled and dimmed when Payment link is OFF. |
| 7 | `bx_pmode` | Partial payment mode | none = full only · emi-only = accept ≥1 EMI · any-amount = accept any partial the customer offers (review-gated). Mutually exclusive. | select → seg | `none`=none · `emi`=emi-only · `any`=any-amount | **emi** | Mirrors to hidden checkbox `bx_ps` (checked unless `none`). |
| 8 | `bx_vehicle` | Vehicle-loan variant (vehicle-number identification) `REVIEW` | ON = per-character vehicle number in opening + FAQ + privacy (cross-family graft — HUMAN-REVIEW before go-live) | toggle | | OFF | Hot axis. When ON, flag `bx_fVeh` shows: *Vehicle content is a reviewed cross-family graft (behaviour pattern only). Confirm the re-voiced Hindi + TTS at intake before use.* |
| — | `bx_clocal` | CLIENT_LOCAL additions (LLM-drafted, second-person REVIEWED — appended below the prompt body) | placeholder `Deviations no block expresses. Empty for most clients.` | textarea 3 rows | | "" | **Hidden** in live UI. It is still in the config export. |

### Hot-axis gate cards

These appear under a toggle while it is ON. They are advisory and **never block Generate**.

- Title: **⚠ Review-gated axis is ON**
- Body: **`<Authority>` required before ship — or turn it off. This does not block Generate.**
  - `bx_legal` → "Head-of-Product boundary sign-off"
  - `bx_cashhome` → "Compliance sign-off", plus the italic note *Live on all BPTP buckets (X / 2 / 3); independent of the field-visit lever.*
  - `bx_vehicle` → "Review sign-off"
- Buttons: **Disarm** (turns the axis off) and **Attach sign-off…**. The second reveals a text input (placeholder `Approver name`) and a **Confirm** button.
- Canonical readback names: Legal proceedings / Cash at home / Vehicle identification / Field visit.

---

## 4 · Escalation SOP (live section `nu-r3-esc-bx_`; originally inside Behaviour)

Label: **Escalation SOP — where do queries/disputes route? (pick at least one; toll-free and supervisor are mutually exclusive)**

| id | Chip label | Default |
|---|---|---|
| `bx_escB` (`bx_mEscB`) | Nearest branch | ON |
| `bx_escT` (`bx_mEscT`) | Toll-free / customer support | ON |
| `bx_escS` (`bx_mEscS`) | Supervisor callback | OFF |

- Mutual exclusion: checking Toll-free unchecks Supervisor, and the reverse.
- Detail `bx_dEscT` (shown when Toll-free ON): **Support / toll-free number (digits only)**, `bx_supno`, text, placeholder `9898789878`.
- Readout `bx_supDerived`:
  - `spoken: —`
  - `spoken: Nine Eight Nine Eight …` (English words, digit by digit)
  - Warning (red): `needs at least 10 digits (N entered) — spoken digit-by-digit`
- Flag `bx_fEsc` (shown when escalation is invalid). Its text depends on the cause:
  - No destination / both toll-free and supervisor: *Pick at least one escalation destination. Toll-free and supervisor callback cannot both be on. Supervisor mode is a review-gated graft (unattested for BPTP).*
  - Toll-free with fewer than 10 digits: *Toll-free / customer support needs at least 10 digits (spoken digit-by-digit).*

---

## 5 · Fixed for this variant (`bx_st4`) — identical static text for ALL variants, hidden in live UI

Heading "4 · Fixed for this variant" (reskin: **FIXED FOR THIS VARIANT · NOT CONFIGURABLE**)

Hint: *Variant-core (not configurable) + axes shipped fixed this version.*

Chips (same on bx / b2v2 / b3; **not** variant-aware):
- `+2-day HARD ceiling · core`
- `broken-PTP anchor · core`
- `generic escalation lever · core`
- `DPD 1–30 table · core`
- `blind-to-payment close · core`
- `RBI 8AM–7PM · core`
- `cash_at_home · configurable`

Flag text:
> **pending:** partial "any-amount" — unattested everywhere (not in UP); supervisor escalation mode — review-gated (unattested for BPTP); branch-OFF / app-OFF channel branches — probe-clean, review-gated (unattested for BPTP); WhatsApp/BOTH + vehicle-ON — probe-clean but not diff-proven, sign-off before go-live.

Several chips here are stale relative to the controls: the ceiling is configurable (1/2/3), there is a field/legal lever on b2v2/b3, and the DPD band differs per variant. A new UI should derive this block per variant. The Docs pane's "Variant-core" list reads: *Pay-now ladder · +2/+3–4/+4 windows · blind-to-payment-status closing · closing invariant · bounce-vs-debit disambiguation · PATH E incl. self-harm protocol · RBI 8 AM–7 PM · language rules · tone/posture.*

---

## 6 · Readiness / blockers

Readiness rail:
- Title: **Build readiness · Generate gates on mandatory fields**
- Big count N, with **blockers must clear to generate** beneath it.
- A list of blockers. Each is prefixed `!` and is clickable to focus the offending field.
- When clear: **All required fields valid — Generate unlocked**.
- Advance button: **Assemble prompt →**, or, disabled, **Clear blockers to assemble**.

| Blocker text (verbatim) | Trigger |
|---|---|
| `Client name (spoken) is empty` | `bx_entity` empty |
| `Agent name is empty` | `bx_agent` empty |
| `Client name (English) is empty` | `bx_eneng` empty |
| `Product description is empty` | `bx_pdesc` empty |
| `Escalation has no destination` | escB, escT and escS all off |
| `Escalation: toll-free and supervisor both on` | escT and escS both on (normally prevented by the auto-uncheck) |
| `Toll-free on but no support number` | escT on, supno empty |
| `Support number needs at least 10 digits` | escT on, supno not `^\d{10,}$` |
| `App mode on but no app name` | chApp on, appname empty |
| `No payment channel selected — turn on at least one of link / branch / app / cash` | linkon, chBranch, chApp and cashhome all off |
| `Custom journey with zero steps` | jmode = custom and jsteps parse to 0 steps |

Engine rule (`bx_gen.disabled`): requires the 4 identity fields, the app name if app is on, valid escalation (≥1 destination, not T+S, 10+ digits if T), and ≥1 parsed step if custom. Fresh-load blockers are: spoken name, English name, product description, toll-free number, and app name.

**Load defaults** (`bx_fw`) fills:
- Entity / English name: First Wave Bank
- Agent: Priya
- Product: Loan
- App: First Wave
- Support number: 9898789878
- Branch hours: 10–14
- Link channel: SMS
- Resend: ONCE
- Journey: default
- Steps and CLIENT_LOCAL: emptied
- `gw` ON, `ps` ON, vehicle OFF, escB ON, escT ON, escS OFF

It does **not** touch variant, fieldvisit, legal, cashhome, accept, ceiling, pmode, namevar or sPL.

---

## 7 · Output phase (02 Output)

Reached via **Assemble prompt →**, which generates.

Top bar:
- Tabs: **Bot prompt** (`bx_vBot`, orig "View: Bot") and **Analyzer** (`bx_vAna`, orig "View: Analyzer")
- Check pills: `ASSEMBLED`, `SELF-TEST`, `FINGERPRINT`, `ANALYZER`, each `✓` or `!`
- Button **Copy** (`bx_copy`, orig "Copy view")

Then the prompt preview `<pre id="bx_preview">`, in Markdown with `## First Message`, `## Objective` … sections.

**CONFIG USED FOR THIS BUILD** (readback table, verbatim keys). Examples are from the defaults and from a modified config:

| Key | Example values |
|---|---|
| Client | First Wave Bank |
| Agent | Priya |
| Product (build) | Loan |
| Payment link | `ON (SMS, resend ONCE)` / `ON (BOTH, resend ONCE)` |
| In-call co-guided link | ON / OFF |
| Branch | ON / OFF |
| App | `ON (First Wave)` |
| Accept PTP | `ON (window today+2)` / `OFF` |
| Partial mode | `EMI-only (≥1 EMI)` / `ANY amount` |
| Vehicle aside | ON / OFF |
| Speak product label | ON |
| Escalation | `branch / toll-free 9898789878` / `branch / supervisor callback` |
| Runtime name var | `@{{callee_name}}` |

The readback has **no rows** for variant, field visit, legal, or cash at home.

**TEST CASES FOR THIS CONFIG — generated from the flags above; ◂ marks the axes that differ from default**

Each line reads "Name: action → expected". Default set:
- Identity gate
- Opener "nahi"
- Pay-now (link ON)
- Link doubt
- Branch
- App
- Accept-PTP
- Partial = EMI-only
- Product label
- Escalation
- Borrow/beg guard

Wording changes with the config. Examples:
- "Accept-PTP: Give a date within 2 days → bot locks the PTP and sets a specific reminder time." becomes, on NO-PTP: "Give ANY future date → bot must NOT lock it, NOT read it back as agreed, NOT promise a callback; captures silently, closes ASAP (NO-PTP)."
- "Partial = ANY ◂ this config: Offer a tiny amount (e.g. ₹500) → bot must ACCEPT it, no minimum, never demand the full EMI. This is the config you are testing."
- "Branch: Ask about branch/cash-at-counter → NOT offered as a payment route."
- "Vehicle aside: Customer mentions their vehicle / it being secured → the vehicle aside is spoken (low-risk branch too)."

Footer: *Generated from the current form state. Re-Generate after changing any control to refresh.*

Artifact buttons (`nu-r3-arts`), with the downloaded file names:

| id | Label (live / original) | Result |
|---|---|---|
| — | Run self-test | shared #runTest |
| `bx_dl` | bot .md / Download bot .md | `<eneng_underscored>_BPTP_BX_bot.md` (**same name for all 3 variants**) |
| `bx_dlA` | analyzer .md / Download analyzer .md | `<eneng>_BPTP_BX_analyzer.md` |
| `bx_rzip` | Ringg .zip / Download Ringg .zip | `<eneng>_ringg.zip`: 7 section files `1_First_Message … 6_Variables` + `7_Analytics_Prompt.md` |
| `bx_mltCTA` | ⇄ Translate | — |
| `bx_expCfg` | config .json / Export config .json | `<eneng>_bx_config.json` (snapshot of every id'd input in the pane + `_bench,_form,_build_hash,_ts`) |
| `bx_fw` | Load defaults / Load First Wave defaults | see §6 |
| `bx_copyvars` | Copy variables / Copy variable list | copies the `@{{var}}` list; feedback text "✓ copied N vars" |

Registry strip: **AWAITING EXPORT** · `<Client> · BPTP · Bucket X|Bucket 2 (+Field) · v2.0|Bucket 3 (+Field +Legal) · no fingerprint yet` · *Download the bot .md or Ringg .zip to mark development finished.*

After export: **✓ Exported successfully**.

Sheet bar: `Sheet: synced` and input placeholder `your name (for exported_by)`.

### Engine panels that are hidden in the live Output

These hidden elements still exist in the DOM:

- **Assembly** `bx_blockmap` chips: `link · <ch>`, `escalation · <set>`, in-call link, EMI salvage, branch, app, journey, vehicle, `+2 ceiling · core`, `broken-PTP · core`, `DPD 1–30 · core`, client_local. These are static and do not track the variant or ceiling.
- **Active disposition codes (pin the analyzer to this set)** `bx_dispmap`: `pay_now`, [`emi_partial_paid` if partial ≠ none], PTP, FPTP, WN, TPC, dispute, refused.
- Stats: bot size / analyzer / unresolved / status (`READY` or `CHECK`).
- **Generate bot + analyzer** (`bx_gen`)
- **Runtime variables — declare these in Ringg** *(auto — this config only)*: `bx_varmap`, placeholder chip "generate first"
- **Copy by section (for Ringg's per-box paste)**: `bx_secChips`, with chips `⧉ <section>`

---

## 8 · Per-variant differences

| Aspect | Bucket X (`bx`) | Bucket 2 (+Field) v2.0 (`b2v2`) | Bucket 3 (+Field +Legal) (`b3`) |
|---|---|---|---|
| DPD (label/registry) | 1–30 | 31–60 | 61–90 |
| Registry flags | none | field-visit | field-visit, legal |
| Bot template / render | `BXTPL` / `renderBXR` | `BX2v2TPL` / `renderBXR2f` | `BX3TPL` / `renderBXR3` |
| Analyzer template | `BXATPL` | `BXATPL` (same as X) | `BX3ATPL` |
| Bot pin golden | `bptpbx-golden-v2.0` | `bptpb2f-golden-v2.0` | `bptpb3-golden-v3.0` |
| `bx_fieldvisit` (default ON) | shown, **inert** | live (7 bot seams) | live (8 bot + 2 analyzer seams) |
| `bx_legal` (default ON) | shown, **inert** | shown, **inert** | live (6 bot + 2 analyzer seams) |
| Field OFF behaviour | — | ≡ Bucket X byte-exact | F off/L off ≡ BX; F on/L off ≡ B2 |
| `bx_cashhome` | live (2 seams) | live | live |
| accept_ptp, ceiling 1/2/3, gw, partial mode, vehicle, channels, link channel, journey, escalation, name var, product label | identical controls, defaults and behaviour on all three | same | same |
| Fixed section / blockmap chips | static (+2 ceiling, DPD 1–30) | same static text | same static text |
| Download names | `_BPTP_BX_bot.md` | same | same |
| Registry strip label | BPTP · Bucket X | BPTP · Bucket 2 (+Field) · v2.0 | BPTP · Bucket 3 (+Field +Legal) |
| Readiness blockers | identical | identical | identical |

Bot-template `[[IF]]` axes shared by all three:
- link_enabled
- partial_salvage
- partial_any
- esc_branch / esc_tollfree / esc_supervisor
- vehicle
- gateway_incall
- ch_app / ch_branch
- accept_ptp
- cash_at_home
- say_product_label

`ptp_ceiling_days`, `link_channel`, `resend`, branch hours, support number and journey are token substitutions.

The analyzer (all variants) gates only on accept_ptp, link_enabled and partial_salvage. The b3 analyzer also gates on field_visit and legal_threat.
