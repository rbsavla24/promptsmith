# Field

Field is a labelled text input with help, and a live hint that either says what's still needed or how the bot will speak the value.

## Use
- Label in sentence case; an optional quiet qualifier after it ("as the bot says it").
- While typing an incomplete value, show an attention hint with the count so far, not a red error.
- When valid, show the spoken form so the person can hear it before shipping.
- Use `aria-invalid="true"` and the danger hint only for values that can never work.

## Consumer provides
`.pb-field` wrapping `label.pb-field__label`, `input.pb-input`, and optionally `.pb-field__help` or `.pb-field__hint(--attention|--danger)`.

## Don't
- Don't tag every field "REQUIRED"; the section nav counts what's left.
