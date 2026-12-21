# SignoffDialog

SignoffDialog collects the approver and reference for a review-gated setting without cluttering the settings list.

## Use
- Open from the "Needs sign-off" badge or the ActionBar.
- "Later" closes it; the setting stays on and the sign-off is listed as pending.
- Focus the first field on open; Escape closes.

## Consumer provides
`.pb-scrim > .pb-dialog[role=dialog][aria-modal=true]` with title, body, two Fields and `.pb-dialog__actions`.

## Don't
- Don't force a sign-off to keep a setting on.
