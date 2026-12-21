# ActionBar

ActionBar is the sticky bar at the bottom of the settings screen: what's left, and the one next step.

## Use
- Not ready: attention icon, "N details left" with the names, and a button that takes the person to the first one.
- Ready: success icon and "Assemble prompt".
- Pending sign-offs are mentioned but never block.

## Consumer provides
`.pb-actionbar` (make it `position: sticky; bottom: 0`) with `.pb-actionbar__status(--attention|--ready)` and `.pb-actionbar__end` buttons.

## Don't
- Don't call unfinished details "blockers" or list them in red.
