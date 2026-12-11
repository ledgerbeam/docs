## Sharing files with Ledgerbeam

Ledgerbeam doesn't ask to sign in to your Google account. Instead, you share the files you want it to read, one of two ways:

- **Share it with Ledgerbeam.** In Drive, click **Share** on the file and add Ledgerbeam's address as a Viewer. The address is shown under **Files** in the connection form. Only Ledgerbeam can open the file this way.
- **Anyone with the link.** Click **Share**, then under **General access** pick **Anyone with the link**. Anyone who has the link can open the file, so use this only for data you're happy to be public.

Then paste each file's link into **Files**, one per line. Up to 15 files are read, with up to 40 tabs across them. CSV and Excel files can be up to 25 MB.

Ledgerbeam can't see anything in your Drive you haven't shared like this, and it only ever reads.

## How files become tables

- A CSV file becomes one table, named after the file. A Google Sheets or Excel file with several tabs becomes one table per tab, named after the file and the tab.
- The first non-empty row is the header row, and its cells become column names.
- Each table holds up to 10,000 rows.
- Numbers, dates and true/false values are recognised, so you can add up and filter on them. Values with leading zeros, like zip codes, stay as text.

Files are read fresh each time you ask, and reused for up to two minutes. If you add tabs or change header names, click **Resync** on the connection.

## Common errors

<AccordionGroup>
  <Accordion title="Ledgerbeam can't open it">
    The file isn't shared with Ledgerbeam's address, and isn't set to Anyone with the link. Share it one of those ways, then click **Resync**.
  </Accordion>
  <Accordion title="It isn't a CSV, Excel or Google Sheets file">
    Only spreadsheets can be read as tables. Export Google Docs, PDFs and other files to CSV first, or upload them as a **CSV & Excel files** connection.
  </Accordion>
  <Accordion title="It's bigger than 25 MB">
    Split the file, or remove columns and rows you don't need.
  </Accordion>
</AccordionGroup>

## Gmail and the rest of Drive

Ledgerbeam doesn't connect to Gmail or browse your whole Drive. To ask about your email or other Drive files alongside your Ledgerbeam data, connect Gmail or Google Drive to your AI app (Claude, ChatGPT and others have their own Google connectors) and connect Ledgerbeam to the same app. See [AI agents](/integrations/ai-agents).
