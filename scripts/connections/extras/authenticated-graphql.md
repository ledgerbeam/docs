## Writing the queries

Each block in **Queries** becomes one table. Separate blocks with a blank line. A block has two parts:

1. **First line**: the table name, a colon, then the path to the list in the response.
2. **The rest**: the GraphQL query.

```graphql
orders: data.orders.nodes
query {
  orders(first: 100) {
    nodes { id total status createdAt customer { id email } }
  }
}

customers: data.customers.edges.#.node
query {
  customers(first: 100) {
    edges { node { id name email createdAt } }
  }
}
```

The path uses dot notation from the top of the response, which always starts with `data`. For Relay-style `edges`, use `#` to step into every item of the array: `data.customers.edges.#.node` gives you each `node`.

Because blank lines split the blocks, a query can't contain a blank line. Keep each query in one piece.

## Headers and auth

Put whatever your API needs to authenticate in **Headers**, one per line, as `Name: value`:

```
Authorization: Bearer eyJhbGciOi...
X-Shopify-Access-Token: shpat_...
```

The field is encrypted with AES-256 and never shown again. Use a token with read-only scopes if your API has them: Ledgerbeam only runs queries, but a read-only token means even a mistake couldn't change anything. `Host` and `Content-Length` lines are ignored.

## How data comes back

- Ledgerbeam sends each query once, as a `POST` with a JSON body. It doesn't page through results, so ask for as many records as your API allows in one go (`first: 100`, `limit: 250` and so on).
- Each table keeps up to 5,000 records. You can have up to 30 queries.
- Only queries run. A block that starts with `mutation` is refused when you save.
- Columns are worked out from the records. Nested objects are flattened one level (`customer { email }` becomes `customer_email`), and lists stay as JSON text.
- Variables and `{placeholders}` aren't filled in. Write values straight into the query.
- The endpoint has to be on the public internet. Private and local addresses are blocked.

Queries run fresh each time you ask and are reused for up to two minutes. If you edit the queries, click **Resync** on the connection so the columns update.

## Query tips

- Select the fields you'll ask about, and include IDs on both sides of a relationship (`customer { id }` on orders, `id` on customers) so Ledgerbeam can join tables.
- Use your API's own filters to pick the records that matter, like `orders(first: 100, sortKey: CREATED_AT, reverse: true)` for the newest orders.
- Name tables the way people talk: `orders`, `customers`, `tickets`.

## Common errors

<AccordionGroup>
  <Accordion title="query block ... should start with “name: path.to.list” and then the query">
    The first line of a block needs a colon and a path, like `orders: data.orders.nodes`, and the query has to start on the next line.
  </Accordion>
  <Accordion title="only queries are allowed, not mutations">
    Remove the mutation. Ledgerbeam only reads.
  </Accordion>
  <Accordion title="Authenticated GraphQL API rejected the credentials (401) or refused access (403)">
    Check **Headers**: each line must be `Name: value`, with the right header name for your API, and the token needs read access to the fields you query.
  </Accordion>
  <Accordion title="table ... is listed twice">
    Two blocks use the same table name. Rename one.
  </Accordion>
  <Accordion title="An error from your API, such as a field that doesn't exist">
    When the list path finds nothing, Ledgerbeam shows the API's first GraphQL error. Try the query in your API's explorer (GraphiQL, Apollo Sandbox) first, then paste it in.
  </Accordion>
  <Accordion title="A table is empty or has one odd row">
    The path doesn't point at the list. Run the query in an explorer and follow the response down to the array, starting from `data`.
  </Accordion>
</AccordionGroup>
