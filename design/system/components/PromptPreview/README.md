# PromptPreview

PromptPreview renders the assembled bot or analyzer prompt so the person can read exactly what the bot will say.

## Use
- Section headings are quiet labels, not markdown `##`.
- `.pb-part`: a part a setting added, with its label. `.pb-part--removed`: shown only when the person asks to see removed parts.
- `.pb-val`: a value the person typed. `.pb-missing`: a value still to fill; clicking it focuses that field.
- `.pb-var`: runtime variables filled per call (`@{{due_date}}`), in mono.

## Consumer provides
`.pb-prompt` container with text (pre-wrap), `h4` section labels and the inline spans above.

## Don't
- Don't highlight every included part with a coloured bar; a soft tint and label are enough.
