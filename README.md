# Ledgerbeam docs

The source for [docs.ledgerbeam.com](https://docs.ledgerbeam.com), built with [Mintlify](https://mintlify.com). Navigation and redirects live in `docs.json`.

## Preview locally

```
npm i -g mint
mint dev
```

Before you push, run `mint broken-links` to catch dead links.

## Connection pages

Most pages under `connections/` are generated from the connector specs in the API repo, so they stay in step with the real fields and tables. Don't edit them by hand. Instead:

1. Change the spec in the API repo (`internal/common/connector/apps/catalog/`), or the hand-written parts here:
   - `scripts/connections/extras/<id>.md` for extra sections on one connection's page
   - `scripts/connections/questions.json` for the example questions
2. Export the catalog from the API repo:
   ```
   DOCS_DUMP=$PWD/../../Sites/ledgerbeam/docs/scripts/connections/catalog.json \
     go test -count=1 -run TestDocsDump ./internal/common/connector/apps/catalog
   ```
   Adjust the path to wherever this repo lives.
3. From this repo's root, run `python3 scripts/connections/generate.py`. It rewrites the connection pages, the catalog on `connections/overview.mdx` and the Connections tab in `docs.json`.

PostgreSQL, MySQL, Supabase and Slack aren't in the connector registry, so their pages are written by hand. They're listed in `HAND_WRITTEN` in the generator.

## Writing style

Write like you're helping a colleague: plain words, short sentences, "you". No em dashes, and no marketing filler like "seamless" or "powerful".

## Publishing

Pushing to the default branch deploys automatically through the Mintlify GitHub app.
