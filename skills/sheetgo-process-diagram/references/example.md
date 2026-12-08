# Worked Example: Inventory Management System

## The requirement
> "I need an inventory system. We register new items, staff check items in and out, and we raise purchase orders when stock runs low. Everything should be done through forms."

## Design reasoning
- **Data entry:** four kinds of manual entry → four **Sheetgo Forms** (Register Item, Check-in, Check-out, Purchase Order). Forms keep data clean and nobody edits the master directly.
- **Core records:** items and stock movements belong together, so they go in one **Inventory Master** sheet (tabs: Items, Movements, Stock with formulas for current stock). Purchase orders get their own **Purchase Orders** sheet.
- **Processing:** a **Filter** picks items where current stock < reorder level, and another Filter picks POs with status = Approved.
- **Outputs:** a **Stock Dashboard** for managers, a **low-stock email alert**, and approved POs turned into a **PDF** from a Docs template and **emailed to the supplier**.
- **Assumptions:** reorder level is stored per item; PO approval is a status column changed by a manager.

## Layout choices
- Forms in column 0, rows 0–3. The three stock forms point to the master on row 1 (the middle of their group).
- The PO chain (form → sheet → PDF → email) sits on row 3 so it reads as one straight line.
- The alert is on row 1.6, so it sits between the dashboard and the PO line without crowding either.

## Spec

```json
{
  "title": "Inventory Management System",
  "subtitle": "Sheetgo workflow: forms capture every stock movement; one master sheet drives alerts, POs and reporting",
  "nodes": [
    {
      "id": "f_reg",
      "icon": "sheetgo_form",
      "label": "Register Item Form",
      "col": 0,
      "row": 0
    },
    {
      "id": "f_in",
      "icon": "sheetgo_form",
      "label": "Check-in Form",
      "col": 0,
      "row": 1
    },
    {
      "id": "f_out",
      "icon": "sheetgo_form",
      "label": "Check-out Form",
      "col": 0,
      "row": 2
    },
    {
      "id": "f_po",
      "icon": "sheetgo_form",
      "label": "Purchase Order Form",
      "col": 0,
      "row": 3
    },
    {
      "id": "inv",
      "icon": "google_sheets",
      "label": "Inventory Master\n(Items, Movements, Stock)",
      "col": 1,
      "row": 1
    },
    {
      "id": "po",
      "icon": "google_sheets",
      "label": "Purchase Orders",
      "col": 1,
      "row": 3
    },
    {
      "id": "dash",
      "icon": "dashboard",
      "label": "Stock Dashboard",
      "col": 2,
      "row": 0
    },
    {
      "id": "alert",
      "icon": "gmail",
      "label": "Low-stock Alert",
      "col": 2,
      "row": 1.6
    },
    {
      "id": "pdf",
      "icon": "pdf",
      "label": "PO Document",
      "col": 2,
      "row": 3
    },
    {
      "id": "mail",
      "icon": "gmail",
      "label": "PO Emailed\nto Supplier",
      "col": 3,
      "row": 3
    }
  ],
  "edges": [
    {
      "from": "f_reg",
      "to": "inv"
    },
    {
      "from": "f_in",
      "to": "inv"
    },
    {
      "from": "f_out",
      "to": "inv"
    },
    {
      "from": "f_po",
      "to": "po"
    },
    {
      "from": "inv",
      "to": "dash"
    },
    {
      "from": "inv",
      "to": "alert",
      "op": "filter",
      "label": "Below reorder level"
    },
    {
      "from": "po",
      "to": "pdf",
      "op": "filter",
      "label": "Approved POs"
    },
    {
      "from": "pdf",
      "to": "mail"
    }
  ],
  "notes": "Low-stock alert: Sheetgo Filter on Inventory Master where Current Stock < Reorder Level, sent as a daily email.\nPO flow: only rows with Status = Approved are turned into PO documents (PDF) and emailed to the supplier."
}
```

## Result
Icons in four columns, the forms on the left feeding the Inventory Master, the dashboard and the filtered alert coming out of it, and the purchase-order chain running along the bottom row.
