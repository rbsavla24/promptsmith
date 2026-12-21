# FileRow

FileRow lists one output file with what it's for and its action.

## Use
- File name in mono; description in plain words.
- One action per row: Copy for text, Download for files.
- `pb-file--child` for files inside a zip.

## Consumer provides
`.pb-file` with `.pb-file__icon`, `.pb-file__text` (`__name`, `__desc`) and a small Button.

## Don't
- Don't show internal codes without a description.
