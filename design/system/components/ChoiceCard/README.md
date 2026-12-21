# ChoiceCard

ChoiceCard is one answer in the new-bot wizard: a large radio with a title and a one-line consequence.

## Use
- One question per screen, 2–3 ChoiceCards, inside `role="radiogroup"` with the question as its label.
- The description says what choosing it changes, in plain words.
- Selecting moves to the next question; the wizard keeps a Back button.

## Consumer provides
`button.pb-choice[role=radio][aria-checked]` holding `.pb-choice__radio` and `.pb-choice__title` / `.pb-choice__desc`.

## Don't
- Don't use jargon as the title ("Post-due", "BPTP") without a plain description.
