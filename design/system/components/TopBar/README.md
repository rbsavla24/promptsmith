# TopBar

TopBar is the light header on every screen: wordmark, a breadcrumb that says where the person is, and quiet global controls.

## Use
- Breadcrumb: "Your bots › <client> · <variant>"; the last crumb is `aria-current="page"` and truncates.
- "Sample text" pill (attention) only while prompts are stand-ins.
- Theme toggle is an icon button with an `aria-label`.

## Consumer provides
`header.pb-topbar` with `.pb-wordmark`, `nav.pb-crumbs`, and `.pb-topbar__end` for pills and icon buttons.

## Don't
- Don't use a dark slab header or mono, tracked-out tags.
- Don't put the primary action here; it lives in the ActionBar.
