## Creating the token

If you connect with a personal access token rather than signing in, create it at [airtable.com/create/tokens](https://airtable.com/create/tokens):

1. Click **Create token** and name it `Ledgerbeam`.
2. Add two scopes: `data.records:read` and `schema.bases:read`. Both are read-only.
3. Under **Access**, add the bases you want Ledgerbeam to see, or a whole workspace.
4. Create the token and paste it into **Personal access token**.

Ledgerbeam only sees bases the token has access to. To add a base later, edit the token in Airtable and add it there. No change is needed in Ledgerbeam, apart from clicking **Resync** so the new tables appear.

## How bases become tables

- Ledgerbeam asks Airtable which bases the token can see, then which tables each base has. Every table becomes a SQL table named after the base and the table: the "Orders" table in the "Shop" base becomes `shop_orders`.
- Up to 40 tables are read in total. Bases the token can't open are skipped.
- Every table gets an `id` (the record ID) and `created_time`, plus one column per field, using the field types from your base:

| Airtable field | In Ledgerbeam |
| --- | --- |
| Number, currency | Number |
| Percent | Fraction: 50% is `0.5` |
| Duration | Seconds |
| Rating, count, autonumber | Whole number |
| Checkbox | `1` or `0` |
| Date, created time, last modified time | Timestamp |
| Multiple select, linked records, lookups, collaborators | Comma-separated text |
| Attachments | File names, comma-separated |
| User fields (collaborator, created by, modified by) | The person's name |
| Formula, rollup | Typed by their result (a numeric formula is a number) |
| Button | Left out |
| Everything else | Text |

- Field names are turned into SQL-friendly column names. When a name has to change ("Due Date" becomes `due_date`), the original is kept in the column's description.
- Each table reads up to 5,000 records, 100 per request.

Records are read fresh each time you ask, and reused for up to two minutes. Click **Resync** after you add tables or fields.

## Query tips

- Linked records come through as the linked record IDs, so to show names, ask Ledgerbeam to match them against the other table's `id`.
- For a big base, give the token access to just the bases you'll ask about, so the 40-table limit goes to the ones that matter.

## Common errors

<AccordionGroup>
  <Accordion title="Airtable rejected the credentials (401)">
    The token is wrong or was deleted. Create a new one and paste it in.
  </Accordion>
  <Accordion title="Airtable refused access (403)">
    The token is missing a scope. It needs both `data.records:read` and `schema.bases:read`.
  </Accordion>
  <Accordion title="A base or table is missing">
    The token doesn't have access to that base, or you've hit the 40-table limit. Add the base to the token in Airtable, then click **Resync**.
  </Accordion>
</AccordionGroup>
