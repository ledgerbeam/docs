## Writing the endpoints list

Each line in **Endpoints** becomes one table. A line has up to four parts, separated by spaces:

```
<table name> <path> <where the list is> <paging>
```

- **Table name**: what you'll call it in questions, like `orders`. It's turned into a SQL-friendly name.
- **Path**: relative to the **Base URL**, query string allowed. Full URLs are refused, so every request stays on your API.
- **Where the list is**: the path to the array in the response, in dot notation. `data` for `{"data": [...]}`, `results.items` for nested lists, or `.` when the response itself is the array. Leave it out and Ledgerbeam uses the whole response.
- **Paging** (optional): how to get the next page. Pick the one your API uses:

| Paging | Use it when | Example |
| --- | --- | --- |
| `next:<path>` | The response includes the URL of the next page | `next:links.next` |
| `cursor:<param>=<path>` | The response includes a cursor you send back as a parameter | `cursor:starting_after=meta.next_cursor` |
| `page:<param>` | Pages are numbered from 1 | `page:page` |
| `offset:<param>` | You skip ahead by a number of records | `offset:offset` |

A full example:

```
# Lines starting with # are ignored
orders     /orders?status=paid         data   next:links.next
customers  /customers                  items  cursor:after=paging.cursor
products   /products?per_page=100      .      page:page
invoices   /invoices?created_after={since_date}  data  offset:offset
```

`{since_date}` in that last line is filled in when Ledgerbeam reads the API. You can use `{since_date}` (YYYY-MM-DD), `{since_iso}`, `{since_unix}` and `{since_ms}` for one year ago, and `{now_date}`, `{now_iso}`, `{now_unix}` and `{now_ms}` for now. They're handy for APIs that would otherwise return years of history.

## Headers and auth

Put auth in **Headers**, one per line, as `Name: value`:

```
Authorization: Bearer sk_live_abc123
X-Api-Version: 2024-01-01
```

The whole field is encrypted with AES-256 and never shown again. `Host` and `Content-Length` lines are ignored. Use a read-only key if your API offers one.

If your API only accepts the key in the URL, you can add it to the path (`/orders?api_key=...`), but prefer a header when there's a choice: **Headers** is encrypted, while the **Endpoints** list is saved as plain settings.

## How data comes back

- Ledgerbeam only sends `GET` requests to the endpoints you list. It never writes.
- Each table reads up to 5,000 records and up to 500 pages, whichever comes first.
- Columns are worked out from the records: numbers, dates and text are typed, nested objects are flattened one level (`customer.email` becomes `customer_email`), and arrays stay as JSON text. Up to 120 columns per table.
- Each response can be up to 32 MB, and each request times out after 45 seconds. Rate limits (`429`) and server errors are retried a few times, honouring `Retry-After`.
- Your API has to be on the public internet. Requests to private or local addresses (`10.x.x.x`, `192.168.x.x`, `localhost`, cloud metadata addresses) are blocked.

The API is read fresh each time you ask, and reused for up to two minutes. If you change the endpoints or the API adds fields, click **Resync** on the connection.

## Query tips

- Ask for filtered lists in the path (`?status=active`, `?per_page=100`) so each page carries more useful records.
- Give tables the names people would use in a question: `invoices`, not `v2_billing_documents`.
- If two endpoints share an ID (`customer_id` on orders, `id` on customers), Ledgerbeam can join them.

## Common errors

<AccordionGroup>
  <Accordion title="endpoint line N needs a table name and a path">
    The line has only one part. Add a space between the table name and the path.
  </Accordion>
  <Accordion title="give a path relative to the base URL">
    Don't start a path with `https://`. Put the host in **Base URL** and only the path on the line.
  </Accordion>
  <Accordion title="didn't understand ...">
    There's an extra word on the line. After the path you can only have the list location and one paging option. Check for stray spaces in a query string.
  </Accordion>
  <Accordion title="REST API rejected the credentials (401) or refused access (403)">
    Check the **Headers** field. Each line must be `Name: value`, and the key needs read access to those endpoints.
  </Accordion>
  <Accordion title="connecting to ... isn't allowed">
    The Base URL resolves to a private or local address. Use the API's public URL.
  </Accordion>
  <Accordion title="A table has one row with all the data in it">
    The list location is wrong, so Ledgerbeam treated the whole response as one record. Look at a response and set the path to the array, for example `data` or `results`.
  </Accordion>
</AccordionGroup>
