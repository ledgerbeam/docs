#!/usr/bin/env python3
"""Generate the Connections tab from the API's connector catalog.

1. Export the catalog from the API repo:
     DOCS_DUMP=$PWD/../docs/scripts/connections/catalog.json \
       go test -run TestDocsDump ./internal/common/connector/apps/catalog
2. Run this script from the docs root:
     python3 scripts/connections/generate.py

It writes connections/<id>.mdx for every app, fills the catalog section of
connections/overview.mdx, and rebuilds the Connections tab in docs.json.

Hand-written content lives next to this script:
  extras/<id>.md      extra sections, inserted after "Connect"
  questions.json      {"<id>": ["example question", ...]}
  images/connections/forms/<id>.webp   a screenshot of the connect form, shown under "Connect"
  providers.json      screenshots from the provider's own docs, placed in the step they help with
Pages listed in HAND_WRITTEN are written by hand and never overwritten.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Screenshots from each provider's own docs: {"<id>": [{"field", "src", "caption", "alt"}]}.
# "field" is the form field the image helps with, "sign_in" for the sign-in step, anything else
# puts it under the form screenshot.
_ps = os.path.join(HERE, "providers.json")
PROVIDER_SHOTS = json.load(open(_ps)) if os.path.exists(_ps) else {}
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "connections")

# Category order and names match the "Add a connection" screen in the app.
CATEGORIES = [
    ("database", "Databases"),
    ("files", "Files"),
    ("payments", "Payments"),
    ("commerce", "E-commerce"),
    ("finance", "Accounting & finance"),
    ("crm", "CRM & sales"),
    ("marketing", "Marketing & email"),
    ("support", "Customer support"),
    ("communication", "Communication"),
    ("analytics", "Product analytics"),
    ("productivity", "Productivity"),
    ("engineering", "Engineering"),
    ("hr", "HR & people"),
    ("identity", "Identity & KYC"),
    ("google", "Google"),
    ("api", "APIs"),
]

# Intros for connections the usual "reads it live from <app>" wording doesn't fit:
# id -> (front matter description, opening paragraph).
INTROS = {
    "file-upload": (
        "Upload CSV and Excel files to Ledgerbeam and ask questions about them.",
        "Upload CSV or Excel files and you can ask questions about them like any other "
        "data. Every Excel tab and every CSV file becomes its own table. The files are kept "
        "encrypted in private storage that only your workspace can read, and you can "
        "remove them whenever you like.",
    ),
}

# Connections that aren't in the app connector registry, written by hand.
HAND_WRITTEN = [
    {"id": "postgresql", "name": "PostgreSQL", "category": "database", "domain": "postgresql.org",
     "icon": "https://cdn.ledgerbeam.com/resources/postgresql.svg",
     "description": "Tables, views and schemas in any PostgreSQL database."},
    {"id": "mysql", "name": "MySQL", "category": "database", "domain": "mysql.com",
     "icon": "https://cdn.ledgerbeam.com/resources/mysql.svg",
     "description": "Tables and views in MySQL and MariaDB databases."},
    {"id": "supabase", "name": "Supabase", "category": "database", "domain": "supabase.com",
     "icon": "https://cdn.ledgerbeam.com/resources/supabase.png",
     "description": "The Postgres database behind your Supabase project."},
    {"id": "slack", "name": "Slack", "category": "communication", "domain": "slack.com",
     "icon": "https://logos.ledgerbeam.com/slack.com",
     "description": "Channels, messages and members in your Slack workspace."},
    {"id": "gmail", "name": "Gmail", "category": "google", "domain": "mail.google.com",
     "icon": "https://logos.ledgerbeam.com/mail.google.com",
     "description": "Ask about your email next to your Ledgerbeam data, in Claude, ChatGPT or another AI app."},
]

# Spec ids whose page lives at a friendlier path.
SLUGS = {"mongo": "mongodb"}

# Old resources/ pages, redirected to their new home.
OLD_RESOURCES = {
    "postgresql": "postgresql", "mysql": "mysql", "supabase": "supabase", "mongodb": "mongodb",
    "oracle": "oracle", "redis": "redis", "elasticsearch": "elasticsearch", "google-sheets": "google-sheets",
    "google-drive": "google-drive", "google-calendar": "google-calendar", "stripe": "stripe",
    "airtable": "airtable", "intercom": "intercom", "rest-api": "rest-api", "graphql": "graphql",
    "authenticated-graphql": "authenticated-graphql",
}

TYPE_NAMES = {"text": "text", "string": "text", "integer": "integer", "int": "integer", "real": "number",
              "float": "number", "number": "number", "boolean": "boolean", "bool": "boolean",
              "timestamp": "timestamp", "datetime": "timestamp", "date": "date", "json": "JSON"}


def slug(app_id):
    return SLUGS.get(app_id, app_id)


def clean(s):
    """Make spec text safe for MDX and keep it free of em and en dashes."""
    if not s:
        return ""
    s = s.replace(" \u2014 ", ", ").replace("\u2014", ", ").replace(" \u2013 ", ", ")
    s = re.sub(r"(\d)\u2013(\d)", r"\1 to \2", s)
    s = s.replace("\u2013", "-")
    # Drive's help names the service account; the app fills in the real address.
    s = s.replace("{service_account}", "Ledgerbeam's address (shown in the form)")
    s = re.sub(r"\bin the connection's window\b", "from the last 365 days", s)
    s = re.sub(r"\bthe connection's window\b", "the last 365 days", s)
    s = re.sub(r"\bin the window\b", "from the last 365 days", s)
    # MDX treats { and < as code; escape them outside inline code spans.
    parts = re.split(r"(`[^`]*`)", s)
    for i, p in enumerate(parts):
        if not p.startswith("`"):
            p = p.replace("{", "\\{").replace("}", "\\}").replace("<", "&lt;").replace(">", "&gt;")
            p = p.replace("178.156.173.145", "[178.156.173.145](/guides/whitelist-ip-addresses)")
            parts[i] = p
    return "".join(parts)


def cell(s):
    return clean(s).replace("|", "\\|").replace("\n", " ")


def sentence(s):
    s = (s or "").strip().rstrip(".")
    if len(s) > 1 and s[0].isupper() and s[1].islower():
        s = s[0].lower() + s[1:]
    return s


def icon(app):
    return app.get("Icon") or app.get("icon") or "https://logos.ledgerbeam.com/" + (app.get("Domain") or app.get("domain"))


def key_label(app):
    kind = app["AuthKind"]
    if kind == "refresh_token":
        return "Use your own app"
    if kind == "client_credentials":
        return "Use client credentials"
    if kind == "basic":
        return "Use an API key"
    return "Use an API key"


def provider_frames(shots, pad="    "):
    """Screenshots from the provider's own docs, as <Frame>s for a step body."""
    out = []
    for s in shots:
        out.append('<Frame caption="%s">\n%s  <img src="%s" alt="%s" />\n%s</Frame>'
                   % (s["caption"].replace('"', "'"), pad, s["src"], s.get("alt", s["caption"]).replace('"', "'"), pad))
    return out


def field_step(f, prev=None, shots=()):
    label = clean(f["label"])
    body = []
    help_text = clean(f.get("help", ""))
    if help_text:
        body.append(help_text)
    if f.get("options"):
        opts = ", ".join("**%s**" % clean(o["name"]) for o in f["options"])
        body.append("Pick one of: %s." % opts)
    if f.get("default") and not f.get("options"):
        body.append("Leave it as `%s` unless you've changed it." % f["default"])
    if not f.get("required"):
        body.append("This one's optional.")
    if not body:
        if prev and f.get("encrypted") and not prev.get("encrypted"):
            body.append("You'll find it in the same place as the %s." % clean(prev["label"]))
        elif f.get("encrypted"):
            body.append("Paste it into **%s**." % label)
        else:
            body.append("Fill in **%s**." % label)
    body += provider_frames([s for s in shots if s.get("field") == f["name"]])
    return '  <Step title="%s">\n    %s\n  </Step>' % (label.replace('"', "'"), "\n\n    ".join(body))


def open_step(name):
    return ('  <Step title="Open %s in Ledgerbeam">\n'
            "    Go to **Connections**, click **Add connection** and pick **%s**. "
            "Give the connection a name you'll recognise later.\n  </Step>" % (name, name))


def test_step():
    return ('  <Step title="Test and connect">\n'
            "    Click **Test connection**. Once it says **Connected**, click **Connect**.\n  </Step>")


def connect_section(app):
    name = clean(app["Name"])
    fields = app.get("Fields") or []
    sign_in, oauth_only = app["SignIn"], app["OAuthOnly"]
    out = ["## Connect %s" % name, ""]
    shots = PROVIDER_SHOTS.get(app["ID"], [])
    field_names = {f["name"] for f in fields}

    def sign_in_steps():
        shared = [f for f in fields if not f.get("key_only") and not f.get("encrypted") and not f.get("picker")]
        picked = [f for f in fields if f.get("picker")]
        steps = [open_step(name)]
        steps += [field_step(f, shared[i - 1] if i else None, shots) for i, f in enumerate(shared)]
        scope_txt = ""
        if app.get("Scopes"):
            scope_txt = (" Ledgerbeam asks for %s and only ever reads."
                         % ", ".join("`%s`" % s for s in app["Scopes"]))
        steps.append('  <Step title="Sign in">\n'
                     "    Click **Continue with %s** and sign in. %s shows you what Ledgerbeam is asking for.%s "
                     "Approve it and you'll come straight back to Ledgerbeam%s.%s\n  </Step>"
                     % (name, name, scope_txt, "" if picked else " with the connection ready",
                        "".join("\n\n    " + fr for fr in provider_frames(
                         [s for s in shots if s.get("field") == "sign_in"]))))
        for f in picked:
            steps.append('  <Step title="Choose %s">\n'
                         "    Google's file picker opens. Pick the %s Ledgerbeam should read (hold Ctrl or Cmd to pick "
                         "several) and click **Select**. Ledgerbeam can only open the files you pick. You can add or "
                         "remove them later in the connection's **Settings**.\n  </Step>"
                         % (clean(f["label"]).lower(), clean(f["label"]).lower()))
        return "<Steps>\n" + "\n".join(steps) + "\n</Steps>"

    def key_steps():
        steps = [open_step(name)]
        if sign_in:
            steps[0] = steps[0].replace("later.", "later. Then switch to **Use an API key**.")
        steps += [field_step(f, fields[i - 1] if i else None, shots) for i, f in enumerate(fields)]
        steps.append(test_step())
        return "<Steps>\n" + "\n".join(steps) + "\n</Steps>"

    if oauth_only:
        out += ["You connect %s by signing in. There's no key to copy." % name, "", sign_in_steps()]
    elif sign_in:
        out += ["There are two ways in. Signing in with %s is the quickest. If you'd rather not, or your admin "
                "prefers handing out keys, connect with credentials instead. You'll get the same data either way."
                % name, "",
                "<Tabs>",
                '  <Tab title="Sign in with %s">' % name, "",
                indent(sign_in_steps(), 4), "", "  </Tab>",
                '  <Tab title="%s">' % key_label(app), "",
                indent(key_steps(), 4), "", "  </Tab>",
                "</Tabs>"]
    elif fields:
        out += [key_intro(app), "", key_steps()]
    else:
        out += ["%s doesn't need any credentials. Add it from **Connections** and you're done." % name]

    shot = form_shot(app["ID"], name)
    loose = [s for s in shots if s.get("field") not in field_names and s.get("field") != "sign_in"]
    if loose:
        shot = "\n\n".join(([shot] if shot else []) + provider_frames(loose, ""))
    if shot:
        # After the intro line, before the steps.
        out[4:4] = [shot, ""] if len(out) > 4 else ["", shot]
    if any(f.get("encrypted") for f in fields):
        out += ["", "<Note>Keys, tokens and passwords are encrypted with AES-256 as soon as you save them. "
                "They're never shown to the AI model.</Note>"]
    if app.get("Docs"):
        out += ["", "If you get stuck finding a value, %s's own guide walks through it: [%s docs](%s)."
                % (name, name, app["Docs"])]
    return "\n".join(out)


def form_shot(app_id, name):
    """A screenshot of the app's connect form, if one has been captured into images/connections/forms."""
    rel = "/images/connections/forms/%s.webp" % app_id
    if not os.path.exists(ROOT + rel):
        return ""
    return ('<Frame caption="The %s form in Ledgerbeam.">\n  <img src="%s" alt="The Connect %s form in Ledgerbeam" />\n</Frame>'
            % (name, rel, name.replace('"', "'")))


def key_intro(app):
    name = clean(app["Name"])
    kind = app["AuthKind"]
    if kind == "refresh_token":
        return ("%s connects through an app you create in your own %s developer account. It takes a few minutes "
                "the first time, and you only do it once." % (name, name))
    if kind == "client_credentials":
        return "You'll need a client ID and secret from %s. Ledgerbeam uses them to fetch short-lived tokens on its own." % name
    if kind == "basic":
        return "All you need are the credentials below. Use a read-only user or key if %s lets you create one." % name
    if kind in ("", "none") and not any(f.get("encrypted") for f in app.get("Fields") or []):
        return "There's no key or sign-in. Fill in the form below and you're done."
    return "All you need is a key from %s. If it lets you pick permissions, read-only is plenty." % name


def indent(s, n):
    pad = " " * n
    return "\n".join(pad + l if l else l for l in s.split("\n"))


def tables_section(app):
    name = clean(app["Name"])
    tables = app.get("Tables") or []
    out = ["## What you can ask about", ""]
    if not tables:
        if app.get("Discover") or app.get("Fetch") or not tables:
            out.append("Ledgerbeam looks at your %s data when you connect and builds its tables from what it finds, "
                       "so you'll see your own structure rather than a fixed list." % name)
        return "\n".join(out)
    out.append("Ledgerbeam turns %s into the tables below. You don't need to know them to ask questions, "
               "but they're a good map of what's possible." % name)
    if app.get("Discover"):
        out.append("")
        out.append("It also looks at your account when you connect, so you may see extra tables that are specific to you.")
    windowed = [t for t in tables if t.get("Windowed")]
    own_limit = any(re.search(r"\b(at most|up to|holds) [\d,]+", n) for n in (app.get("Notes") or []))
    limits = "Each table holds up to %s rows." % "{:,}".format(max(t.get("MaxRows") or 5000 for t in tables))
    if len({t.get("MaxRows") for t in tables}) > 1:
        limits = "Tables hold up to 5,000 rows unless noted."
    if own_limit:
        limits = ""
    if windowed:
        limits += " Time-based tables cover the last 365 days."
    if limits:
        out += ["", limits.strip()]
    out += ["", "<AccordionGroup>"]
    for t in tables:
        desc = clean(t.get("Description", "")) or "&nbsp;"
        extra = []
        if t.get("Optional"):
            extra.append("Only filled in if your plan or permissions include it.")
        if t.get("Windowed") and "365 days" not in desc:
            extra.append("Covers the last 365 days.")
        if (t.get("MaxRows") or 5000) != 5000:
            extra.append("Up to {:,} rows.".format(t["MaxRows"]))
        out.append('  <Accordion title="%s">' % t["Name"])
        out.append("    " + desc + ((" " + " ".join(extra)) if extra else ""))
        cols = t.get("Columns") or []
        described = any(c.get("Description") for c in cols)
        if cols and described:
            out += ["", "    | Column | Type | What it is |", "    | --- | --- | --- |"]
        elif cols:
            out += ["", "    | Column | Type |", "    | --- | --- |"]
        for c in cols:
            row = "    | `%s` | %s |" % (c["Name"], TYPE_NAMES.get(str(c["Type"]).lower(), c["Type"] or "text"))
            out.append(row + (" %s |" % cell(c.get("Description", "")) if described else ""))
        out.append("  </Accordion>")
    out.append("</AccordionGroup>")
    return "\n".join(out)


def troubleshooting(app):
    name = clean(app["Name"])
    items = []
    if not app["OAuthOnly"] and app.get("Fields"):
        items.append(("Test connection fails with an authentication error",
                      "The key or token was mistyped, revoked or has expired. Copy it again from %s, watch for "
                      "spaces at either end, and paste it back in. If you rotated the key in %s, update the "
                      "connection in Ledgerbeam too." % (name, name)))
    items.append(("Some tables come back empty",
                  "Usually the key or the user you signed in with can't see that data. Check its permissions in %s. "
                  "If the account genuinely has no records of that kind (no refunds yet, say), the table stays empty."
                  % name))
    if app["SignIn"]:
        items.append(("Signing in doesn't bring you back to Ledgerbeam",
                      "Some %s workspaces need an admin to approve new apps. Ask your admin to approve Ledgerbeam, "
                      "or connect with a key instead." % name if not app["OAuthOnly"] else
                      "Some %s workspaces need an admin to approve new apps. Ask your admin to approve Ledgerbeam and "
                      "try again." % name))
    if any(t.get("Windowed") for t in app.get("Tables") or []):
        items.append(("Older records are missing",
                      "Time-based tables only go back 365 days, and each table holds up to 5,000 rows. For "
                      "anything older, ask about totals over a shorter range or connect the database behind it."))
    out = ["## Troubleshooting", "", "<AccordionGroup>"]
    for title, body in items:
        out += ['  <Accordion title="%s">' % title, "    " + body, "  </Accordion>"]
    out.append("</AccordionGroup>")
    return "\n".join(out)


def page(app, questions):
    name = clean(app["Name"])
    first, _, rest = (app["Description"] or "").partition(". ")
    desc = sentence(first)
    rest = clean(rest.strip())
    if rest and not rest.endswith("."):
        rest += "."
    parts = ["---",
             'title: "%s"' % name.replace('"', "'"),
             'description: "Connect %s to Ledgerbeam and ask about your %s."' % (name, clean(desc).replace('"', "'")),
             'icon: "%s"' % icon(app),
             "---", "",
             "{/* Generated by scripts/connections/generate.py from the API's connector specs. "
             "Edit the spec, extras/%s.md or questions.json, not this file. */}" % app["ID"], ""]
    parts.append("Connect %s and you can ask questions about your %s. Ledgerbeam reads it live, "
                 "with read-only access, each time you ask. Nothing is copied out of %s and stored." % (name, clean(desc), name))
    if rest:
        parts[-1] = parts[-1].replace(" Ledgerbeam reads it live", " " + rest + " Ledgerbeam reads it live", 1)
    if app["ID"] in INTROS:
        title, intro = INTROS[app["ID"]]
        parts[2] = 'description: "%s"' % title
        parts[-1] = intro
    qs = questions.get(app["ID"]) or []
    if qs:
        parts += ["", "Here are a few things people ask:", ""]
        parts += ["- %s" % clean(q) for q in qs]
    parts += ["", connect_section(app)]
    extra = os.path.join(HERE, "extras", app["ID"] + ".md")
    if os.path.exists(extra):
        parts += ["", open(extra).read().strip()]
    parts += ["", tables_section(app)]
    notes = app.get("Notes") or []
    if notes:
        parts += ["", "## Good to know", ""] + ["- %s" % clean(n) for n in notes]
    parts += ["", troubleshooting(app), ""]
    text = "\n".join(parts)
    assert "\u2014" not in text, app["ID"]
    return text


def card(entry):
    return ('  <Card title="%s" href="/connections/%s" icon="%s" horizontal>\n    %s\n  </Card>'
            % (entry["name"], entry["slug"], entry["icon"], entry["description"]))


def main():
    catalog = json.load(open(os.path.join(HERE, "catalog.json")))
    qpath = os.path.join(HERE, "questions.json")
    questions = json.load(open(qpath)) if os.path.exists(qpath) else {}
    os.makedirs(OUT, exist_ok=True)

    entries = []
    for app in catalog:
        s = slug(app["ID"])
        with open(os.path.join(OUT, s + ".mdx"), "w") as f:
            f.write(page(app, questions))
        entries.append({"slug": s, "name": clean(app["Name"]), "category": app["Category"], "icon": icon(app),
                        "description": clean(app["Description"])})
    for h in HAND_WRITTEN:
        entries.append({"slug": h["id"], "name": h["name"], "category": h["category"], "icon": h["icon"],
                        "description": h["description"], "hand": True})

    def order(e):
        # Built-in databases first, then alphabetical.
        return (0 if e.get("hand") and e["category"] == "database" else 1, e["name"].lower())

    groups = []
    cards = []
    for cat, label in CATEGORIES:
        items = sorted((e for e in entries if e["category"] == cat), key=order)
        if not items:
            continue
        groups.append({"group": label, "pages": ["connections/" + e["slug"] for e in items]})
        cards += ["### %s" % label, "", "<CardGroup cols={2}>"] + [card(e) for e in items] + ["</CardGroup>", ""]
    unknown = {e["category"] for e in entries} - {c for c, _ in CATEGORIES}
    if unknown:
        sys.exit("categories without a heading: %s" % unknown)

    # Fill the catalog in the overview page.
    ov = os.path.join(OUT, "overview.mdx")
    text = open(ov).read()
    start, end = "{/* catalog:start */}", "{/* catalog:end */}"
    a, b = text.index(start) + len(start), text.index(end)
    text = text[:a] + "\n\n" + "\n".join(cards).rstrip() + "\n\n" + text[b:]
    open(ov, "w").write(text)

    # Rebuild the Connections tab: the fixed pages first, then a group per category.
    dj = os.path.join(ROOT, "docs.json")
    docs = json.load(open(dj))
    tabs = docs["navigation"]["tabs"]
    tab = next(t for t in tabs if t["tab"] == "Connections")
    tab["groups"] = [g for g in tab["groups"] if g["group"] in ("Get started", "Networking & access")] + groups
    redirects = [r for r in docs.get("redirects", []) if not r["source"].startswith("/resources/")]
    redirects.append({"source": "/resources/overview", "destination": "/connections/overview"})
    for old, new in sorted(OLD_RESOURCES.items()):
        redirects.append({"source": "/resources/" + old, "destination": "/connections/" + new})
    docs["redirects"] = redirects
    with open(dj, "w") as f:
        json.dump(docs, f, indent=2, ensure_ascii=False)
        f.write("\n")

    total = len(entries)
    print("%d connections (%d generated, %d hand-written)" % (total, len(catalog), len(HAND_WRITTEN)))


if __name__ == "__main__":
    main()
