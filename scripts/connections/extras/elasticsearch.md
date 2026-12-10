## Create a read-only API key

Ledgerbeam lists your indices with `_cat/indices` and reads documents with `_search`. That needs the `monitor` privilege at both the cluster and index level, plus `read` on the indices.

In Kibana, open **Dev Tools** and run this, with your own index names:

```json
POST /_security/api_key
{
  "name": "ledgerbeam",
  "role_descriptors": {
    "ledgerbeam_read": {
      "cluster": ["monitor"],
      "indices": [
        {
          "names": ["orders", "events-*"],
          "privileges": ["read", "view_index_metadata", "monitor"]
        }
      ]
    }
  }
}
```

Copy the `encoded` value from the response and paste it into **API key**. Ledgerbeam sends it as `Authorization: ApiKey <encoded>`, so the `id` or `api_key` values on their own won't work.

Prefer a username and password? Create a role with the same privileges and a user that has it:

```json
POST /_security/role/ledgerbeam_read
{
  "cluster": ["monitor"],
  "indices": [
    { "names": ["orders", "events-*"], "privileges": ["read", "view_index_metadata", "monitor"] }
  ]
}

POST /_security/user/ledgerbeam
{
  "password": "a-strong-password",
  "roles": ["ledgerbeam_read"]
}
```

## How indices become tables

- Ledgerbeam lists open indices matching **Indices** (or all of them if you leave it empty), sorted by name, and reads up to 30.
- Indices whose names start with a dot are skipped. That includes system indices and the backing indices of data streams (`.ds-...`), so data streams aren't read today. Point **Indices** at regular indices or aliases of them.
- Each table is up to 5,000 documents from that index, read with a `match_all` search in index order. That's not necessarily the newest 5,000.
- Columns come from each document's `_source`. Nested objects are flattened one level (`customer.email` becomes `customer_email`); arrays and deeper objects stay as JSON text. The document `_id` isn't included, so keep an ID field in `_source` if you need one.

Documents are read fresh each time you ask, and reused for up to two minutes. Click **Resync** on the connection when your mappings change.

## Query tips

- List specific indices or patterns in **Indices** (`orders, events-2026-*`). Smaller, focused indices give better answers than 30 random ones.
- For logs and other big time-based data, create an index or alias that holds the recent window you care about, since only 5,000 documents per index are read.
- The URL must be reachable on the public internet. Ledgerbeam won't connect to private or internal addresses (like `10.x.x.x` or `localhost`).

## Common errors

<AccordionGroup>
  <Accordion title="Elasticsearch refused access (403)">
    The key or user lacks a privilege. `_cat/indices` needs `monitor` on the cluster and on the indices. Recreate the key with the role above.
  </Accordion>
  <Accordion title="Elasticsearch rejected the credentials (401)">
    Check you pasted the `encoded` API key, or the right username and password. API keys can also expire.
  </Accordion>
  <Accordion title="connecting to ... isn't allowed">
    The URL points at a private or local address. Use your deployment's public HTTPS endpoint. On Elastic Cloud, that's the Elasticsearch endpoint shown for the deployment.
  </Accordion>
  <Accordion title="No tables, or only some indices show up">
    Indices starting with `.` and closed indices are skipped, and only the first 30 by name are read. Check the **Indices** field, and remember data streams aren't read yet.
  </Accordion>
  <Accordion title="couldn't reach Elasticsearch">
    The host didn't answer. Check the URL (including `https://` and the port, if your cluster isn't on 443), and that any traffic filter allows `178.156.173.145`.
  </Accordion>
</AccordionGroup>
