## Create a read-only user

Give Ledgerbeam its own user with the built-in `read` role on one database. It can list collections and read documents, and nothing else.

In `mongosh`, connected as an admin:

```javascript
use admin
db.createUser({
  user: "ledgerbeam",
  pwd: passwordPrompt(),
  roles: [{ role: "read", db: "app" }]
})
```

Swap `app` for your database. Because the user lives in `admin`, add `?authSource=admin` to the connection string if it isn't there already:

```
mongodb://ledgerbeam:password@db.example.com:27017/?authSource=admin
```

On **MongoDB Atlas**, go to **Security** > **Database Access** > **Add New Database User**. Choose password authentication, then under **Database User Privileges** pick **Built-in Role** > **Only read any database**, or add a **Specific Privilege** of `read` on just your database. Atlas connection strings (`mongodb+srv://...`) already handle the auth source.

Don't forget **Network Access**: add `178.156.173.145` there, or Ledgerbeam's connection times out. See [Allow Ledgerbeam's IP](/guides/whitelist-ip-addresses).

## How collections become tables

MongoDB has no fixed schema, so Ledgerbeam works out the columns from your documents:

- Every collection in the database becomes a table, in alphabetical order, up to 30. `system.*` collections are skipped.
- Each table holds the newest 5,000 documents, sorted by `_id` (which follows insert time for normal ObjectIDs).
- `_id` becomes a column called `id`. ObjectIDs show as their hex string.
- Nested objects are flattened one level: `customer.email` becomes `customer_email`. Arrays and deeper objects are kept as JSON text.
- Dates become timestamps, and `Decimal128` values become numbers.
- Columns come from the fields Ledgerbeam finds in the documents, up to 120 per collection. A field that only appears in old documents beyond the newest 5,000 won't show up.

Ledgerbeam reads the collections fresh each time you ask (results are reused for up to two minutes), so new documents show up straight away. If you add a collection or a new field, open the connection and click **Resync** to update the column list.

## Query tips

- Ask about recent activity. Questions like "orders this month" fit the newest-5,000 window well. "Total orders since 2019" on a big collection will only count what's in the window, and Ledgerbeam tells you when a table hit the 5,000 cap.
- If you have more than 30 collections, connect a database that holds the ones you need, or create a user whose `read` role is on a smaller database.

## Common errors

<AccordionGroup>
  <Accordion title="the connection string starts with mongodb:// or mongodb+srv://">
    Paste the full connection string, including the scheme. Atlas gives you one under **Connect** > **Drivers**.
  </Accordion>
  <Accordion title="server selection error, or context deadline exceeded">
    Ledgerbeam couldn't reach any server within 10 seconds. On Atlas, add `178.156.173.145` under **Network Access**. On a self-hosted server, allow it in your firewall and make sure `bindIp` isn't only `127.0.0.1`.
  </Accordion>
  <Accordion title="Authentication failed">
    Check the username and password, and the auth source. A user created in `admin` needs `authSource=admin` in a `mongodb://` string. Special characters in the password must be URL-encoded (`@` becomes `%40`).
  </Accordion>
  <Accordion title="couldn't list collections: not authorized">
    The user has no role on the database in the **Database** field. Grant `read` on that database, or fix the database name (it's case-sensitive).
  </Accordion>
</AccordionGroup>
