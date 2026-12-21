# HOME / entry experience — extracted from bench.html

Source: `/tmp/claude-0/s/125375645661/scratchpad/bench/bench.html`:
- static markup: lines 1360–1413
- scope flow `VARIANTS`/`STEPS`/`build()`: ~4685–4935
- registry wiring: `structural.js` ~4937
- relayout: `r3.js` ~5375+

Static markup and the live DOM differ: r3.js regroups the registry into family accordions and restyles the header. Below, **live** is what a user sees and **markup** is the raw HTML.

Shots:
- `shots/home.png` — first screen
- `shots/home_expanded.png` — Expand all
- `shots/home_pdm_family.png`
- `shots/newbuild_1_when.png` through `shots/newbuild_4_oncall.png`
- `shots/newbuild_5_result.png`

---

## 1. Global chrome

### Header (dark bar)
- **Live, Home:** wordmark `REZOLV/BENCH` (the slash is accented) plus a small tag `PROTOTYPE`. Right-side readout: `not assembled`.
- **Live, elsewhere:** a back button appears left of the wordmark:
  - `← Registry` during New build and on Configure
  - `← Configure` on Output
- Readout on a PDM pane after assembly: `assembled · no fp on this pane`.
- **Markup** (replaced in live):
  - brand `REZOLV BENCH`
  - subline *Verified goldens · deterministic assembly · no prompt editing*
  - proof strip `FINGERPRINT —` · `SELF-TEST not run` · `STATE registry`

### Top navigation (live)
Left primary tab: **`Bot registry`** (the active Home).

Right utility links, in order:
1. `⇄ TRANSLATE` — opens the "Multi-language Translate · DRAFT ENGINE" panel
2. `GOLDEN SOURCE` — "Goldens — read-only cloning parents"
3. `DOCS` — "What this is…"
4. `DEPLOYMENTS` — "Deployments — who shipped what, where"
5. `SELF-TEST` — "Self-test — does this file still produce the verified outputs?"
6. `CHANGELOG` — append-only version log

The per-bot pane tabs (`UP Post-Due v4.0`, `PDM Maintain`, `PDM PayNow`, …) exist only as hidden mechanism buttons. Users reach bots only through the registry or New build.

The nav bar is hidden during New build and on Configure/Output. Only the header with the back button remains.

### Footer (every page)
> Lineage: v1.0 round-trip 0-diff vs live · v2.0 byte-identical · v3.0 content-equivalent · v3.1 journey slot (fingerprints unchanged). Custom-journey content must be human-reviewed before build.

---

## 2. Home = "Registry" (what a non-engineer sees first)

### Header row
- Title **`Registry`**
- Mono meta: `10 live · 1 legacy · 3 families`
- Primary button, right: **`New build`**
- Secondary button: `Expand all`, which toggles to `Collapse all`

### Family accordions
Each family has a caret `▸`, a name, a mono sub-line, and a green count chip.

On first load, Post-Due is open and the others are closed. Opening one family closes the others (accordion). `Expand all` opens all three.

| Family header | Sub-line | Count chip |
|---|---|---|
| Post-Due · Ultra Pushy | Post-due UP · 1–30 / 31–60 / 61–90 | 3 LIVE · 1 LEGACY |
| BPTP · Ultra Pushy | Broken payment promise · 1–30 / 31–60 / 61–90 | 3 LIVE |
| Pre-Due · PDM | Pre-due reminder · pre-due | 4 LIVE |

### Rows
Each row is a `<button>` with these columns:
- **variant name**
- **flag chips** (mono, grey)
- **DPD**
- **state chip** (`LIVE` in green; `LEGACY` greyed)

Clicking a row opens that variant's Configure directly. Each row's aria-label reads `Open <full name> in Configure`.

| Family | Live row label | Flags | DPD | State | Full name (aria / markup) | id → pane |
|---|---|---|---|---|---|---|
| Post-Due UP | Bucket X · v4.0 | — | 1–30 | LIVE | Post-Due UP · v4.0 (Bucket X) | `nu-cardUP4` → up4 |
| | Bucket 2 (+Field) · v4.0 | field-visit | 31–60 | LIVE | Post-Due UP · Bucket 2 (+Field) | `cardUPB2` → upb2 |
| | Bucket 3 (+Field +Legal) · v4.0 | field-visit, legal | 61–90 | LIVE | Post-Due UP · Bucket 3 (+Field +Legal) | `cardUPB3` → upb3 |
| | Ultra Pushy · v3.2 | — | — | LEGACY | Post-Due Ultra Pushy · v3.2 | `cardUP` → build |
| BPTP | Bucket X | — | 1–30 | LIVE | BPTP Ultra Pushy · Bucket X | `cardBPTP` → buildbptp (bx) |
| | Bucket 2 (+Field) · v2.0 | field-visit | 31–60 | LIVE | BPTP Ultra Pushy · Bucket 2 (+Field) · v2.0 | `cardBPTP2v2` → buildbptp (b2v2) |
| | Bucket 3 (+Field +Legal) · v3.0 | field-visit, legal | 61–90 | LIVE | BPTP Ultra Pushy · Bucket 3 (+Field +Legal) · v3.0 | `cardBPTP3` → buildbptp (b3) |
| Pre-Due PDM | PDM Non-NACH w/ PL | pay-link | pre-due | LIVE | PDM Non-NACH w/ PL | `cardPdmNN` → pdmPayNow, answers `{when:pre,nach:no}` |
| | PDM LR | maintain | pre-due | LIVE | PDM LR | `cardPdmLR` → pdmMaintain, `{when:pre,nach:yes,risk:low}` |
| | PDM HR no PL | high-risk | pre-due | LIVE | PDM HR no PL | `cardPdmHRnoPL` → pdmMaintain, `{…risk:high,oncall:no}` |
| | PDM HR w/ PL | high-risk, pay-link | pre-due | LIVE | PDM HR w/ PL | `cardPdmHRwPL` → pdmPayNow, `{…risk:high,oncall:yes}` |

The four PDM rows hold the scope answers, not a variant key. A click runs the same `resolve()` → open pane → `applyScope()` path as the New build flow. The pane therefore opens with the same locked "set by scope" rows and the same variant name; see PDM_forms.md §0.

Markup-only elements that do not appear in live:
- Heading "Bot registry"
- Hint: *Each row is a known variant and opens its Configure directly. Not sure which? Use **New build** above to answer the scope questions.*
- Column header `STATE · VARIANT · FAMILY · DPD · FLAGS`
- The New-build band copy that `build()` injects:
  - `Start here`
  - `New build`
  - *Not sure which variant? Answer up to three questions and this resolves to the right pane. Already know the variant? Pick its card below — cards open Configure directly.*
  - `New build →`

r3 moves that button into the Registry header as `New build`, and the band is not shown.

---

## 3. "New build" question flow

Clicking **New build** replaces the page with a single white card on an otherwise empty page. The header shows `← Registry`, and the footer stays. Each step shows:
- a breadcrumb **trail** of earlier answers, joined with ` › ` (mono, blue)
- a **question** (large)
- **help text** (small)
- option **cards**, each with a bold label and a grey sub-label
- a `← start over` link once anything has been answered

Clicking an option advances immediately; there is no Next button.

### Branching
- **when = pre:**
  - `nach`:
    - **no** → result **PDM · NACH not registered + on-call payment**
    - **yes** → `risk`:
      - **low** → result **PDM · Low risk**
      - **high** → `oncall`:
        - **no** → **PDM · High risk**
        - **yes** → **PDM · High risk + on-call payment**
- **when = post:**
  - `ptp`, then `dpd`, which gives one of 6 results:
    - UP: `up4`, `upb2`, `upb3`
    - BPTP: `bx`, `b2v2`, `b3`

### Steps (verbatim)
| key | Question | Help | Options: **label** — sub-label |
|---|---|---|---|
| when | What kind of call is this? | Where the account sits relative to its due date. | **Pre-due** — Before the due date — reminder, not collection · **Post-due** — After the due date — collection |
| nach | Is a NACH mandate registered? | Pre-due has no DPD band and no PTP history. The mandate is what decides whether the call can rely on auto-debit. | **Yes — NACH registered** — Auto-debit will attempt on the due date · **No mandate** — Pay on the call, plus a NACH-registration pitch |
| risk | Repayment risk posture? | Drives whether the bot mentions bounce history and how firmly it pushes. | **Low risk** — Warm reminder · clean repayment history · **High risk** — One concerned bounce mention · firmer push |
| oncall | Collect payment on the call? | High-risk pre-due can either wait for the mandate or co-guide a pay-now link. | **No — rely on the mandate** — Maintain-balance reminder only · **Yes — co-guide pay-now** — Pay-now link on the call |
| ptp | Is there a prior promise-to-pay that was broken? | A broken PTP routes to the BPTP family rather than the standard Ultra-Pushy line. | **Yes — PTP was broken** — BPTP family · **No prior PTP** — Standard Post-Due UP family |
| dpd | Which DPD band? | Days past due decides the bucket, and with it the field-visit and legal levers. | **DPD 1–30** — Bucket X — no field, no legal · **DPD 31–60** — Bucket 2 — field-visit lever · **DPD 61–90** — Bucket 3 — field + legal levers |

### Trail chip wording
| Answer | Trail chip |
|---|---|
| when | `Pre-due` / `Post-due` |
| nach | `NACH registered` / `No mandate` |
| risk | `Low risk` / `High risk` |
| oncall | `Pay on call` / `Mandate only` |
| ptp | `Broken PTP` / `No prior PTP` |
| dpd | `DPD 1–30` etc. |

Example: `Pre-due › NACH registered › High risk › Pay on call`.

### Result card (`shots/newbuild_5_result.png`)
- Trail
- Inner bordered card:
  - mono kicker **`RESOLVED VARIANT`**
  - **variant name** (bold)
  - grey **why** line
- Primary button **`Open Configure →`**
- Link `← start over`

| Variant name | Why line |
|---|---|
| Post-Due UP · v4.0 (Bucket X) | No prior PTP · DPD 1–30 |
| Post-Due UP · Bucket 2 (+Field) | No prior PTP · DPD 31–60 · field-visit lever |
| Post-Due UP · Bucket 3 (+Field +Legal) | No prior PTP · DPD 61–90 · field + legal levers |
| BPTP Ultra Pushy · Bucket X | Broken PTP · DPD 1–30 |
| BPTP Ultra Pushy · Bucket 2 (+Field) · v2.0 | Broken PTP · DPD 31–60 |
| BPTP Ultra Pushy · Bucket 3 (+Field +Legal) | Broken PTP · DPD 61–90 |
| PDM · Low risk | NACH registered · low risk · mandate auto-debits, no in-call payment |
| PDM · High risk | NACH registered · high risk · bounce-history mention, no in-call payment |
| PDM · High risk + on-call payment | NACH registered · high risk · co-guided pay-now on the call |
| PDM · NACH not registered + on-call payment | No mandate · pay-now on the call + NACH-registration pitch |

### What "Open Configure →" does
1. `openPane(pane, variant)` shows the target pane in phase `01 Configure`. For BPTP it also sets `bx_variant`.
2. `applyScope(v)`:
   - writes `v.set` onto the real controls, firing change and input events
   - keeps the earlier value in `data-r3-prior`
   - stamps the pane with `data-r3-variant-name` and `data-r3-scope-path` (the trail text)
   - **locks** each `v.scoped` toggle: it is disabled, greyed, and tagged `set by scope`
3. Collapses the scope card, so a later return to Home shows a fresh Registry rather than a stale result.

On Configure, the Scope card shows the pane name only (`PDM · Maintain-Balance` / `PDM · Pay-Now`). The resolved variant name appears again on the Output page's export strip: `<client> · <variant name> · no fingerprint yet`.

Post-due results set no scoped levers; they only choose the pane.
