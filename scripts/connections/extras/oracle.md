## Create a read-only user

Ledgerbeam needs a user that can log in and read the tables you care about. Connect as an admin (for example in SQL*Plus or SQL Developer) and run:

```sql
CREATE USER ledgerbeam IDENTIFIED BY "a-strong-password";
GRANT CREATE SESSION TO ledgerbeam;
```

Then give it read access to the tables. `READ` is better than `SELECT` here, because it can't lock rows.

On Oracle Database 23ai, grant a whole schema in one line:

```sql
GRANT READ ANY TABLE ON SCHEMA sales TO ledgerbeam;
```

On older versions, grant each table. This loop does every table in the `SALES` schema:

```sql
BEGIN
  FOR t IN (SELECT table_name FROM all_tables WHERE owner = 'SALES') LOOP
    EXECUTE IMMEDIATE 'GRANT READ ON SALES."' || t.table_name || '" TO ledgerbeam';
  END LOOP;
END;
/
```

Run it again after you add tables. Then put `SALES` in the connection's **Schema** field.

If the tables belong to the user you connect as, leave **Schema** empty and Ledgerbeam reads that user's own tables.

## How tables are read

- Ledgerbeam lists the tables in the schema (from `all_tables`, or `user_tables` when **Schema** is empty) in alphabetical order and reads up to 30. Views aren't included.
- Each table holds up to 5,000 rows, read with `FETCH FIRST 5000 ROWS ONLY`. There's no `ORDER BY`, so on a bigger table you get 5,000 rows in whatever order Oracle returns them, not necessarily the newest. This needs Oracle 12c or later.
- Table and column names are lowercased into SQL-friendly names: `ORDER_LINES` becomes `order_lines`.
- `NUMBER` columns become whole numbers or decimals depending on their scale, and `DATE` and `TIMESTAMP` columns become timestamps.
- Reading the whole schema has a 90-second limit.

Ledgerbeam reads the tables fresh each time you ask, and reuses them for up to two minutes. Click **Resync** on the connection after adding tables or columns.

## Query tips

- Oracle works best here for small and medium tables: lookups, reference data, recent records. For a table with millions of rows, ask about things the first 5,000 rows can answer, or point Ledgerbeam at a schema of summary tables or materialized views copied into tables.
- If a table you expect is missing, it's either beyond the first 30 alphabetically or the user can't read it.

## Common errors

<AccordionGroup>
  <Accordion title="ORA-01017: invalid username/password; logon denied">
    The username or password is wrong. Oracle passwords can be case-sensitive.
  </Accordion>
  <Accordion title="ORA-12514: listener does not currently know of service requested">
    The **Service name** isn't right. It's the service, not the SID. Run `SELECT value FROM v$parameter WHERE name = 'service_names';` or check `tnsnames.ora`. For a pluggable database, use the PDB's service (often something like `ORCLPDB1`).
  </Accordion>
  <Accordion title="couldn't connect to Oracle: ... timeout">
    Ledgerbeam couldn't reach the listener. Allow `178.156.173.145` on port `1521` (or your listener's port). See [Allow Ledgerbeam's IP](/guides/whitelist-ip-addresses). On Oracle Cloud, add an ingress rule to the VCN's security list.
  </Accordion>
  <Accordion title="ORA-01045: user lacks CREATE SESSION privilege">
    Run `GRANT CREATE SESSION TO ledgerbeam;`.
  </Accordion>
  <Accordion title="couldn't be read: ORA-00942: table or view does not exist">
    The user can see the table in the list but can't read it. Grant `READ` on it.
  </Accordion>
  <Accordion title="TLS errors">
    Set **TLS** to **On** only if your listener accepts TCPS on that port. Autonomous Database needs TLS, and Ledgerbeam can't use a wallet, so set **Mutual TLS (mTLS) authentication** to **Not required** on the database.
  </Accordion>
</AccordionGroup>
