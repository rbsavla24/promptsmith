# OptionTile

OptionTile is a multi-select tile for choosing payment routes or escalation paths.

## Use
- Each tile: what it is and a short "how" line.
- Turning a tile on reveals its details (channel, hours, app name) right below the grid.
- If two tiles exclude each other, switching one on turns the other off and the help text says so.

## Consumer provides
`.pb-tiles` grid of `button.pb-tile[aria-pressed]` with `.pb-tile__box` (check svg), `.pb-tile__title`, `.pb-tile__desc`.

## Don't
- Don't show a "✓" prefix in text; the box carries the state.
