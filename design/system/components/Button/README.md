# Button

Button runs one action; use primary for the single next step on a screen, secondary for alternatives and quiet for low-weight links like "Start over".

## Use
- One primary button per view: the step that moves the build forward ("Assemble prompt", "Open settings").
- `pb-btn--sm` inside rows (file copy, download).
- A button that cannot act yet keeps its place and says why in its label ("2 details left") with `aria-disabled="true"`; clicking it should take the person to the first missing detail, not do nothing.

## Consumer provides
A `<button>` (or `<a>` for navigation) with classes `pb-btn` + one of `pb-btn--primary | --secondary | --quiet`, optional `pb-btn--sm`, a sentence-case verb label and an optional 16px icon.

## Don't
- Don't use all caps or a disabled grey button with no reason given.
- Don't put two primary buttons side by side.
