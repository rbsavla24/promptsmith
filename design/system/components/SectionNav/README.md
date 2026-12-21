# SectionNav

SectionNav is the left rail of the settings screen: each section with a step mark and how much is left, so the person always knows what remains.

## Use
- Sections are named for what they decide, in plain words ("How they can pay"), not codes ("02 · PAYMENT MODES").
- State: "Done" (success mark), "N left" in attention, or "Optional".
- The current section gets `aria-current="true"`.

## Consumer provides
`nav.pb-snav` with anchor links; each link holds `.pb-snav__mark` (number or check, `--done` when complete), the label, and `.pb-snav__state`.

## Don't
- Don't show missing details in red; nothing is wrong yet, it's just unfinished.
