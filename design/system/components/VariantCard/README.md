# VariantCard

VariantCard shows one bot variant in the home grid: its band, a one-sentence plain-language description, its levers and that it is live.

## Use
- Group cards under their family heading ("After the due date · Broken promise").
- Description in plain words first; internal codes ("PDM HR w/ PL", "v2.0") go in the quiet footer.
- The whole card is one button that opens settings.

## Consumer provides
`button.pb-vcard` with `.pb-vcard__top` (band pill, live badge), `.pb-vcard__name`, `.pb-vcard__desc`, `.pb-vcard__tags` (Badges) and `.pb-vcard__foot`.

## Don't
- Don't repeat "LIVE" on every row in caps; one small live badge is enough.
