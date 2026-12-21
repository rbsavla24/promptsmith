# Notice

Notice is an inline message block with an icon, a short title and one line of next step.

## Use
- Attention: unfinished work. Success: done. Danger: something that can't work as set. Info: context.
- Title says the state; body says what to do.
- Use `role="status"` (or `role="alert"` for danger).

## Consumer provides
`.pb-notice.pb-notice--<kind>` with an icon svg and a div holding `.pb-notice__title` and text.

## Don't
- Don't use a coloured left border or colour alone; the icon and words carry meaning.
