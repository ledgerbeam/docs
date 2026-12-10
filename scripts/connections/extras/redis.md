## Create a read-only ACL user

On Redis 6 or later, give Ledgerbeam a user that can read keys and server stats but can't write or run anything risky:

```
ACL SETUSER ledgerbeam on >a-strong-password ~* resetchannels -@all +@read +@connection -@dangerous +info +select
```

Reading it left to right: start with nothing (`-@all`), allow read commands and connection basics, take away anything Redis marks as dangerous (that removes `KEYS`, among others), then add back `INFO` for the server stats table and `SELECT` in case your URL picks a database other than `0`. The order matters, because `INFO` is in the dangerous category too.

To limit Ledgerbeam to some keys, replace `~*` with a pattern such as `~user:*`.

Then put the user in the connection URL:

```
rediss://ledgerbeam:a-strong-password@redis.example.com:6379/0
```

Use `rediss://` (two s's) when the server uses TLS, which most managed services do. Remember to save the ACL (`ACL SAVE`, or your config file) so it survives a restart. On managed services like Redis Cloud, create the user and role in their console instead.

## What Ledgerbeam reads

Redis becomes two tables.

**keys** has one row per key matching your **Key pattern**:

- `key`, `type` (string, hash, list, set, zset or stream), `length` (characters for strings, items for everything else) and `ttl_seconds` (empty if the key doesn't expire).
- `value`: strings up to 2,000 characters, whole hashes, the first 50 items of lists and sorted sets (with scores), and 50 random members of sets. Long values are cut at 2,000 characters. Streams show their length only.

**server_info** has one row per `INFO` field, with `section`, `name` and `value`. That's memory use, connected clients, hit rates, keyspace sizes and the rest of `INFO`.

Ledgerbeam finds keys with `SCAN` (never `KEYS`), so it doesn't block the server. It stops at 5,000 keys and reads within 60 seconds. Data is read fresh each time you ask and reused for up to two minutes.

## Query tips

- Set **Key pattern** to the keys you care about, like `session:*` or `queue:*`. With the default `*` on a big database, you get an arbitrary 5,000 keys.
- Good questions are about shape and health: "How many session keys expire in the next hour?", "Which key types use the most items?", "What's the memory usage and hit rate?"
- Values are text. Ledgerbeam can still pull fields out of JSON strings, but a hash is shown as a JSON object, not split into columns.

## Common errors

<AccordionGroup>
  <Accordion title="the connection URL looks like redis://user:password@host:6379/0">
    The URL couldn't be parsed. Start it with `redis://` or `rediss://`, and URL-encode special characters in the password.
  </Accordion>
  <Accordion title="WRONGPASS invalid username-password pair">
    Check the username and password. If you only set `requirepass` and have no ACL users, use `default` as the username.
  </Accordion>
  <Accordion title="couldn't read Redis keys: NOPERM">
    The ACL user can't run `SCAN`, `TYPE` or `TTL`. Use the `ACL SETUSER` line above. If you set a key pattern on the user (`~user:*`), the connection's **Key pattern** must stay inside it.
  </Accordion>
  <Accordion title="The server_info table is missing">
    The user can't run `INFO`. Make sure `+info` comes after `-@dangerous` in the ACL rule.
  </Accordion>
  <Accordion title="i/o timeout">
    Ledgerbeam can't reach the server. Allow `178.156.173.145` on the Redis port (see [Allow Ledgerbeam's IP](/guides/whitelist-ip-addresses)), and check whether the server expects TLS (`rediss://`).
  </Accordion>
</AccordionGroup>
