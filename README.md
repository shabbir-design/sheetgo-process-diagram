# Sheetgo Process Diagram

**Client requirement in → Sheetgo process flow slide out.**

A Claude skill for solutions engineers. Paste a client's requirement ("we need an inventory system with check-in, check-out, item registration and purchase orders, all through forms") and Claude:

1. Works out how the solution would be built in **Sheetgo**: Sheetgo Forms, webhooks, file and folder connections, master Google Sheets, Filter / Merge / Split / Left-join steps, documents, PDFs and emails, plus **Google Apps Script** only where Sheetgo alone isn't enough.
2. Draws it as a **single PowerPoint slide** in Sheetgo's SOW style: product icons, short labels, curved arrows and the Sheetgo logo.
3. Renders the slide, checks it for overlaps, and fixes the layout.
4. Replies with the `.pptx` and a short summary of the workflow, its assumptions and any Apps Script parts, ready to paste into a Statement of Work.

![Example: inventory management system](examples/inventory-system.png)

*Example output for an inventory system: four Sheetgo Forms feed an Inventory Master, which drives a stock dashboard and a filtered low-stock alert. Purchase orders flow from form to sheet to PDF to the supplier's inbox.*

## Install (Claude Code)

```
/plugin marketplace add https://github.com/shabbir-design/sheetgo-process-diagram
/plugin install sheetgo-process-diagram@shabbir-sheetgo-skills
```

Then describe the requirement, or use the command:

```
/sheetgo-diagram The client wants employees to submit expense claims through a form, managers approve them, and finance gets a monthly summary per department.
```

## Use in Claude.ai

Zip the `skills/sheetgo-process-diagram` folder (or download the `.skill` file from Releases) and upload it in your skills settings, if your plan allows custom skills.

## How it works

```
skills/sheetgo-process-diagram/
  SKILL.md                          workflow Claude follows
  scripts/build_slide.py            JSON spec → one-slide PPTX (python-pptx)
  references/sheetgo-components.md  what Sheetgo can do + which icon to use + when to use Apps Script
  references/diagram-spec.md        JSON spec format and layout rules
  references/example.md             worked inventory example
  assets/icons/                     Sheetgo icon library + logo
commands/sheetgo-diagram.md         /sheetgo-diagram slash command
examples/                           sample spec, slide and preview
```

Claude writes a small JSON spec (nodes on a column/row grid, edges with optional Filter/Merge/Split/Join steps), and `build_slide.py` turns it into the slide. Connectors are attached to the icons, so the slide stays editable: move an icon in PowerPoint or Google Slides and its lines follow.

You can run the script yourself:

```bash
pip install python-pptx
python skills/sheetgo-process-diagram/scripts/build_slide.py examples/inventory-system.json my-slide.pptx
```

## About

Built by Shabbir, a Solutions Engineer at Sheetgo who designs and delivers end-to-end client automations and AI agents.

## License

Code and instructions: MIT. Logos and product icons are trademarks of their owners; see [NOTICE.md](NOTICE.md).
