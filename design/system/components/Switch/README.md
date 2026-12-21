# Switch

Switch is a setting row: an on/off switch, its name and one help line saying what the bot will do when it's on.

## Use
- Help text describes the bot's behaviour in plain words, not "ON = … OFF = …".
- A review-gated setting carries an attention "Needs sign-off" badge; the sign-off itself happens in SignoffDialog.
- A setting fixed by the chosen variant is disabled with a neutral lock badge that says why.

## Consumer provides
`.pb-setting` with `label.pb-switch > input[type=checkbox][role=switch] + span` and `.pb-setting__text` (`__name`, `__help`). Add `data-locked` for scope-locked rows.

## Don't
- Don't inline approval forms inside the row.
