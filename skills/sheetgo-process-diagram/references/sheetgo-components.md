# Sheetgo Components & Icons

This is what Sheetgo can do, and which icon to use for each part of a workflow. Keep this file up to date as Sheetgo adds features; the skill relies on it.

## Data sources (how data gets in)

| Need | Sheetgo component | Icon name |
|---|---|---|
| People enter data manually (register, check-in, request, approval) | **Sheetgo Form**: writes each submission as a row in a sheet | `sheetgo_form` |
| Another app sends data the moment something happens (website order, CRM event, payment) | **Webhook as a source**: unique URL that receives POST requests | `webhook` (API icon) |
| Pull data from a third-party app on a schedule | **API integration** with the app's token/key | `api` |
| Client exports Excel/CSV reports from another system | **File connection** to Excel/CSV in Drive, OneDrive, SharePoint or Dropbox | `excel`, `csv` |
| Many files dropped into one place (one per branch, month, vendor) | **Files in a folder**: new files are picked up automatically | `drive_folder` |
| Data arrives as email attachments | **Email source** (Gmail/Outlook attachments saved to a folder or sheet) | `gmail` |
| Data lives in a warehouse/database | BigQuery or database source | `bigquery`, `database` |
| Specific apps | Shopify, QuickBooks, etc. via integrations | `shopify`, `quickbooks` |
| Cloud storage locations | Google Drive, OneDrive, SharePoint, Dropbox | `google_drive`, `onedrive`, `sharepoint`, `dropbox` |

## Core storage

| Need | Component | Icon name |
|---|---|---|
| Master records, logs, processing tabs, reports | **Google Sheets** file (tabs inside it are described in the label or notes) | `google_sheets` |
| Client must stay in Excel | Excel file as destination | `excel` |

## Processing steps (operations)

Use these as an `op` on an edge (one source → one destination) or as a small node of their own when several lines go in or out.

| Need | Sheetgo step | Icon name |
|---|---|---|
| Send only rows that meet a condition (status = Approved, stock < reorder level) | **Filter** (by condition, query or cell color) | `filter` |
| Combine many sources into one tab (all branches → master) | **Merge** (stacks rows from multiple sources) | `merge` |
| Distribute one sheet into many (per team, region, client) | **Split** (one source → multiple files/tabs) | `split` |
| Enrich rows with columns from another sheet by a key (add price from item list) | **Left-join** | `join` |
| Plain copy from A to B | **Transfer**: just draw the arrow, no op icon | — |

Two-way sync between files is possible; draw two arrows if it matters to the story.

## Outputs (what people receive)

| Need | Component | Icon name |
|---|---|---|
| Generated documents from a template (POs, certificates, contracts) using smart tags | **Document generation** | `google_docs` |
| Same, delivered as PDF | **PDF** | `pdf` |
| Send emails, alerts, or documents as attachments | **Email** | `gmail` |
| Reports and KPIs | Dashboard tab / Looker Studio | `dashboard`, `analytics` |

Multi-step automations are normal: data → document → PDF → email in one chain.

## Scheduling

Connections can run on a schedule (hourly, daily, weekly, monthly) or when triggered (form submission, webhook). Mention the frequency in edge labels or notes when it matters ("Daily").

## Google Apps Script (when the requirement needs it)

Sheetgo handles data movement, processing and outputs. Add Apps Script only for the parts Sheetgo can't do natively, and show each script as its own `apps_script` node labelled with what it does.

| Requirement | Why Apps Script |
|---|---|
| Auto-generate IDs or numbers (PO-0001, item codes) on new rows | Runs logic when a row is added |
| Buttons or custom menus in the sheet ("Approve", "Generate report") | Sheet UI actions |
| Actions on edit (timestamp when status changes, lock a row after approval) | onEdit triggers |
| Calling an external API that Sheetgo has no integration for, or a request with custom auth | UrlFetch with custom requests |
| Complex calculations or loops that formulas can't handle cleanly | Custom functions |
| Sending custom-formatted emails with conditional content beyond Sheetgo email steps | MailApp/GmailApp |

Rule of thumb: if a Sheetgo step or a formula can do it, use that. Every script is code someone has to maintain, so keep scripts few and clearly labelled.

## Design rules

1. **Sheetgo first, Apps Script when needed.** Build with Sheetgo-native components, and add Apps Script only where the requirement needs something Sheetgo can't do (see the table above). Name each script by its job in the diagram.
2. **One master per record type.** Forms and sources feed the master, and everything downstream reads from it. This avoids conflicting copies.
3. **Formulas stay in Sheets.** Calculations (stock levels, totals, matching logic) live in tabs of the master sheet. Mention them in the label or notes, not as separate icons.
4. **Show business names.** "Inventory Master", not "Sheet1".
5. **If Sheetgo can't do it natively** (e.g., a real-time two-way sync with a system that has no API), say so in the summary and propose the closest workable option, such as a scheduled file export into a Drive folder.

## All available icon names

`sheetgo_form`, `google_sheets`, `excel`, `csv`, `drive_folder`, `google_drive`, `onedrive`, `sharepoint`, `dropbox`, `api` (alias `webhook`), `bigquery`, `database`, `gmail`, `google_docs`, `pdf`, `dashboard`, `analytics`, `shopify`, `quickbooks`, `apps_script`, `op_filter` (`filter`), `op_merge` (`merge`), `op_split` (`split`), `op_join` (`join`, `lookup`)

Aliases also accepted: `form`, `sheet`, `sheets`, `folder`, `docs`, `email`, `drive`, `db`, `report`.
