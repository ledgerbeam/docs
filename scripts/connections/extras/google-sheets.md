## Choosing spreadsheets

**Spreadsheets** is optional:

- **Leave it empty** and Ledgerbeam reads your 15 most recently edited spreadsheets. Handy for a quick start, but the set changes as you work.
- **List the ones you want** for a connection that stays put. Paste links or IDs, one per line (commas work too). The ID is the long part of the link between `/d/` and `/edit`:

```
https://docs.google.com/spreadsheets/d/1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789/edit
1ZyXwVuTsRqPoNmLkJiHgFeDcBa9876543210
```

Up to 15 spreadsheets are read. Ledgerbeam signs in with read-only access: it can read your sheets and see file names in Drive, but it can't edit or create anything.

## How tabs become tables

- Every tab becomes a table named after the spreadsheet and the tab, in snake case. The "Sheet1" tab of "Budget 2026" becomes `budget_2026_sheet1`.
- The first non-empty row is the header row, and its cells become column names. Empty header cells become `column_1`, `column_2` and so on, and repeated names get `_2`, `_3`.
- Completely empty rows are skipped.
- Each tab holds up to 10,000 rows, and up to 40 tabs are read across all spreadsheets.
- Numbers come through as raw values, not as formatted: a cell showing `$1,250.00` is read as `1250`, and `45%` is read as `0.45`. Dates come through as you see them in the sheet, and Ledgerbeam types the column as a date when the values look like dates.

Sheets are read fresh each time you ask, and reused for up to two minutes, so edits show up almost straight away. If you add tabs or change header names, click **Resync** on the connection.

## Getting good answers from a sheet

Ledgerbeam reads each tab like a database table, so tidy tabs give better answers:

- Put the header row at the top. Titles, notes or blank rows above it get read as the header instead.
- One table per tab. Two tables side by side, or a summary block under the data, end up mixed into the same columns.
- Keep one kind of value per column. A `date` column with "TBC" in some rows turns into text.
- Avoid merged cells in the header row. Only the first cell of a merge has the text.
- Give columns plain names: `amount`, `customer`, `due_date`.

## Common errors

<AccordionGroup>
  <Accordion title="No spreadsheets were found">
    The account you signed in with has no spreadsheets, or none you listed could be opened. List them by link in **Spreadsheets**, and make sure that Google account can open them.
  </Accordion>
  <Accordion title="Spreadsheet ... couldn't be read">
    That file isn't shared with the account you signed in with, or the ID is wrong. Open the link in your browser while signed in as that account to check.
  </Accordion>
  <Accordion title="A tab's columns have odd names">
    The header row isn't the first row with content. Move titles and notes off the top of the tab, then click **Resync**.
  </Accordion>
  <Accordion title="Numbers are being treated as text">
    Some cells in that column hold text, like "n/a" or a stray space. Clean them up or leave them blank.
  </Accordion>
</AccordionGroup>
