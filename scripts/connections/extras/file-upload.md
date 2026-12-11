## Uploading files

Drop CSV or Excel (.xlsx) files onto the form, or click to browse. Each file can be up to 20 MB, and you can add up to 20 files to one connection. Files are checked as they upload, so a file Ledgerbeam can't read is caught straight away.

To add or remove files later, open the connection's **Settings**, change the list and click **Save**, then **Resync**. A file you remove is deleted from storage, and deleting the connection deletes all of its files.

The data doesn't update by itself. When you have a newer version of a file, remove the old one and upload the new one. For data that changes often, connect the source directly, or use [Google Sheets](/connections/google-sheets) or [Google Drive](/connections/google-drive) so Ledgerbeam reads the latest version each time.

## How files become tables

- A CSV file becomes one table, named after the file. An Excel file becomes one table per tab, named after the file and the tab.
- Commas, semicolons, tabs and pipes all work as CSV separators. Ledgerbeam works out which one from the first line.
- The first non-empty row is the header row, and its cells become column names.
- Each table holds up to 50,000 rows, and up to 40 tables are read per connection.
- Numbers, dates and true/false values are recognised. Values with leading zeros, like zip codes, stay as text.

## Common errors

<AccordionGroup>
  <Accordion title="It isn't a CSV or Excel (.xlsx) file">
    Older .xls files and other formats can't be read. Open the file in Excel or Google Sheets and save it as .xlsx or CSV.
  </Accordion>
  <Accordion title="Line ... isn't valid CSV">
    The file has a broken quote or an unusual format on that line. Open it in a spreadsheet app and save it as CSV again.
  </Accordion>
  <Accordion title="A table's columns have odd names">
    The header row isn't the first row with content. Remove titles and notes from the top of the file, then upload it again.
  </Accordion>
</AccordionGroup>
