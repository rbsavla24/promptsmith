The Prompt Builder is where the Rezolv team turns a client brief into a Hindi-English collections voice bot. People use it for long, careful sessions, and the bots it builds talk to customers who owe money. The interface is calm, plain-spoken and exact: it never shouts at the person setting it up, and its words model the respect the bot must show the customer.

## Principles

- **Calm over urgent.** Use `attention` (amber) for anything still to do: a missing name, a pending sign-off. Use `danger` only for a real error the person must fix, like a support number with 9 digits. Never colour an unfinished form red.
- **Plain words first, team names second.** Lead with what a thing does ("Missed promise · overdue 61–90 days"), then the internal name ("BPTP · Bucket 3 · v3.0") in `ink-3`.
- **Show the consequence.** Every setting change says what it did to the bot and the analyzer, in the live preview.
- **One decision per screen** in the new-bot wizard. Every answer stays clickable so people can go back.

## Content fundamentals

- Sentence case everywhere: headings, buttons, badges, labels. Never all caps, never letter-spaced monospace labels.
- Speak to the person as "you"; the product does not say "I" or "we" except in the wizard's end card ("We'll start from here").
- Count what is left, kindly: "2 details left", "Everything's ready". Not "Clear 2 blockers".
- Escalation levers are described as facts, never threats: "The bot may mention a field visit factually — never as a threat or an opener."
- Hindi lines stay in Devanagari as the bot speaks them; do not transliterate in the UI.
- No emoji. No exclamation marks except in a success toast ("Copied").

## Color

- Page: `canvas`. Cards, inputs, top bar: `surface` with a `line` border and `shadow-card`. Wells inside a card (preview, nested settings): `surface-sunken`.
- Text: `ink` for primary, `ink-2` for help and descriptions, `ink-3` for meta and placeholders. All three pass 4.5:1 on `canvas`, `surface` and `surface-sunken` in both themes.
- `brand` is the only accent: primary buttons, selected choices, active nav, links and the focus ring. Text on a brand fill is `on-brand`; selected backgrounds are `brand-soft` with `brand-ink` text.
- In the prompt preview: included parts on `brand-soft`, typed values on `value-soft` with `value-ink`, missing values as `attention-soft` chips, removed parts on `removed-soft` with `removed-ink` (shown only when asked).
- Status always pairs colour with an icon and a word (`success`, `attention`, `danger`). Never rely on hue alone.

## Type

- One family, Hind, chosen because it sets Latin and Devanagari as one voice. Load it from Google Fonts with weights 400–700; fallback `Noto Sans Devanagari`.
- `display` once per screen; `title` for wizard questions; `heading` for card titles; `body` for everything else; `small` for help; `label` for field labels and badges; `caption` is the floor — nothing below 12px.
- `prompt` (15/26) for the assembled prompt so mixed Hindi and English breathe.
- `code` (IBM Plex Mono) only for file names and runtime variables like `@{{due_date}}`.

## Space, shape, depth

- Card padding `space-5`; gap between cards `space-4`; between page sections `space-6`.
- Inputs and buttons `radius-md`; cards and dialogs `radius-lg`; chips `radius-sm`; switches and segmented controls `radius-pill`.
- Borders do the separating; `shadow-card` is a whisper. `shadow-raised` is for things that float: dialogs, the sticky action bar, toasts.
- No gradients, no coloured left-border cards, no decorative illustration.

## States and motion

- Focus ring: 2px solid `brand`, 2px offset, on every interactive element (3:1 or better on every surface).
- Hover darkens a brand fill to `brand-hover`; a selected choice gets a `brand` border and `brand-soft` fill.
- A control that cannot be used yet still explains why in words ("Needs a payment link first"), with a lock icon.
- Motion explains change, confirms an action or keeps people oriented; it never decorates. Durations 120 / 180 / 240ms; easings standard `cubic-bezier(.2,0,0,1)`, enter `cubic-bezier(.22,1,.36,1)`, exit `cubic-bezier(.4,0,1,1)`; distances 4px and 8px. Nothing loops and nothing blocks input.
- The one longer motion: when a setting adds or removes a prompt part, that part flashes `brand-soft` and fades over 1.2s. Typing never flashes.
- Never animate typing, counts, tab switches, hover lift, theme changes or the focus ring.
- Under `prefers-reduced-motion`, movement and state changes are instant, overlays become 120ms fades, and the change flash stays because it carries meaning.
- Fonts are self-hosted with `font-display: block` so text never re-wraps when Hind arrives.

## Layout

- Home: one column of families, each a responsive grid of `VariantCard`s.
- Set up: `SectionNav` left, form centre, live `PromptPreview` right; under 1200px the preview becomes a drawer, under 860px the nav becomes a strip. `ActionBar` sticks to the bottom.
- Review gating happens in `SignoffDialog`, never as a form stuffed inside a setting row.

## Iconography

Line icons drawn inline as SVG: 24px grid, stroke 1.75, round caps and joins, `currentColor`. There is no icon font and no logo file yet: the wordmark is "Rezolv" set in Hind 700 in `ink`.
