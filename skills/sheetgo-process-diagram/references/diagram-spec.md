# Diagram Spec Format

`scripts/build_slide.py` takes a JSON file like this:

```json
{
  "title": "Inventory Management System",
  "subtitle": "One line explaining the solution",
  "nodes": [
    {"id": "f_in", "icon": "sheetgo_form", "label": "Check-in Form", "col": 0, "row": 0},
    {"id": "inv",  "icon": "google_sheets", "label": "Inventory Master", "col": 1, "row": 0}
  ],
  "edges": [
    {"from": "f_in", "to": "inv"},
    {"from": "inv", "to": "alert", "op": "filter", "label": "Low stock"}
  ],
  "notes": "Speaker notes: detailed logic, schedules, assumptions.",
  "arrows": true
}
```

## Fields

**Top level**
- `title` (optional): shown top-left in bold. Leave it out if the slide will sit under a heading in a document (as in SOWs), because the document already titles it.
- `subtitle` (optional): one short line under the title
- `nodes` (required): the icons
- `edges` (optional): the connecting lines
- `notes` (optional): goes into the slide's speaker notes. Put detailed rules here.
- `arrows` (optional, default `true`): arrowheads on lines

**Node**
- `id`: unique, short, no spaces
- `icon`: an icon name from `sheetgo-components.md`. `op_*` icons (filter/merge/split/join) render smaller, as process steps.
- `label`: text under the icon; use `\n` for a manual line break
- `col`: column, 0 = leftmost. Columns are spread evenly across the slide.
- `row`: vertical position, 0 = top. Give **every** node a row so related items line up across columns; fractions like `1.5` place a node between rows. If any node lacks `row`, each column is simply centered and spread evenly.

**Edge**
- `from`, `to`: node ids. Lines go from the right side of the source to the left side of the target (or top/bottom within the same column).
- `op` (optional): `filter`, `merge`, `split` or `join`, drawn as a small icon in the middle of the line
- `label` (optional): at most 3 words, shown under the middle of the line
- `dashed` (optional): `true` for optional or occasional flows

## Layout limits
- Up to 5 columns and 5 rows reads well. The script warns beyond 6.
- Keep node labels under ~25 characters per line.
- When several sources feed one sheet, put them in the same column on consecutive rows and the target on the middle row.
