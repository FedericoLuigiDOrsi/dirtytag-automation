#!/usr/bin/env python3
"""Turn a live n8n workflow export into a copy that is safe to publish.

Usage:
  python3 tools/sanitize_n8n.py <export.json> <out.json>   # sanitize
  python3 tools/sanitize_n8n.py --check <file> [<file>...]  # fail if anything sensitive is left
  FORBID=<terms.txt> python3 tools/sanitize_n8n.py --check ...  # also fail on private terms
                                                              # (one per line, kept outside the repo)

What it removes: credentials, node and webhook ids, version ids, Airtable
base/table/field/record ids, private hosts, bucket URLs, emails, chat ids,
the full Airtable schema cached inside each node, and anything shaped like a
token. Public API hosts (Airtable, the AI gateway) stay, so the flow still reads.
"""
import json
import os
import re
import sys

PUBLIC_HOSTS = {"airtable.com", "api.airtable.com", "api.apiyi.com", "img.shields.io", "www.w3.org", "cdn.jsdelivr.net"}
KEEP_TOP = ("name", "nodes", "connections")
KEEP_NODE = ("name", "type", "typeVersion", "position", "parameters", "onError",
             "retryOnFail", "maxTries", "waitBetweenTries", "alwaysOutputData",
             "executeOnce", "notes")

RULES = [
    ("airtable_id", re.compile(r"\b(app|tbl|fld|viw|rec|wfl|usr|sel)(?=[A-Za-z0-9]*\d)[A-Za-z0-9]{14}\b")),
    ("uuid", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)),
    ("hex32", re.compile(r"\b[0-9a-f]{32,}\b", re.I)),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("ipv4", re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b")),
    ("tailnet", re.compile(r"\b[\w.-]+\.ts\.net\b")),
    ("api_key", re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}|xox[abp]-[A-Za-z0-9-]{10,}|pat[A-Za-z0-9]{14}\.[a-f0-9]{20,})\b")),
    ("bearer", re.compile(r"Bearer\s+[A-Za-z0-9._-]{16,}")),
    ("drive_id", re.compile(r"\b1[A-Za-z0-9_-]{24,43}\b")),
    ("n8n_id", re.compile(r"\b(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[a-z])(?=[A-Za-z0-9]*[A-Z])[A-Za-z0-9]{16}\b")),
    ("long_number", re.compile(r"(?<![\w.])-?\d{9,13}(?![\w.])")),
]
URL = re.compile(r"https?://([A-Za-z0-9.-]+)(:\d+)?")


class Redactor:
    def __init__(self):
        self.seen = {}

    def token(self, kind, value):
        key = (kind, value)
        if key not in self.seen:
            n = sum(1 for k in self.seen if k[0] == kind) + 1
            self.seen[key] = f"<{kind.upper()}_{n}>"
        return self.seen[key]

    def text(self, s):
        def url(m):
            host = m.group(1).lower()
            return m.group(0) if host in PUBLIC_HOSTS else f"https://{self.token('host', host).strip('<>').lower().replace('_', '-')}.example"
        s = URL.sub(url, s)
        for kind, rx in RULES:
            if kind == "airtable_id":
                s = rx.sub(lambda m: m.group(1) + self.token("id", m.group(0)).strip("<>"), s)
            else:
                s = rx.sub(lambda m, k=kind: self.token(k, m.group(0)), s)
        return s

    def walk(self, v):
        if isinstance(v, str):
            return self.text(v)
        if isinstance(v, list):
            return [self.walk(x) for x in v]
        if isinstance(v, dict):
            out = {}
            for k, x in v.items():
                if k in ("cachedResultUrl", "credentials", "webhookId"):
                    continue
                if k == "schema" and isinstance(x, list):
                    continue  # the whole Airtable table schema, not needed to read the flow
                if k in ("dataTableId", "workflowId", "errorWorkflow"):
                    x = {**x, "value": self.token("id", str(x.get("value")))} if isinstance(x, dict) else self.token("id", str(x))
                out[k] = self.walk(x)
            return out
        return v


def sanitize(src):
    data = json.load(open(src, encoding="utf-8"))
    r = Redactor()
    out = {k: data[k] for k in KEEP_TOP if k in data}
    nodes = []
    for n in out["nodes"]:
        clean = {k: n[k] for k in KEEP_NODE if k in n}
        if n.get("credentials"):
            clean["credentials"] = {t: {"name": f"{t} (set your own)"} for t in n["credentials"]}
        nodes.append(r.walk(clean))
    out["nodes"] = nodes
    out["connections"] = r.walk(out["connections"])
    out["name"] = r.text(out.get("name", ""))
    return out


def check(paths):
    bad = 0
    terms = []
    if os.environ.get("FORBID"):
        terms = [l.strip() for l in open(os.environ["FORBID"], encoding="utf-8") if l.strip()]
    for p in paths:
        text = open(p, encoding="utf-8").read()
        for term in terms:
            n = text.lower().count(term.lower())
            if n:
                print(f"{p}: private term #{terms.index(term) + 1}: {n} times")
                bad += n
        for kind, rx in RULES:
            for m in rx.finditer(text):
                print(f"{p}: {kind}: {m.group(0)[:40]}")
                bad += 1
        for m in URL.finditer(text):
            host = m.group(1).lower()
            if host not in PUBLIC_HOSTS and not host.endswith(".example"):
                print(f"{p}: host: {host}")
                bad += 1
    print(f"{len(paths)} files checked, {bad} findings")
    return 1 if bad else 0


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        sys.exit(check(sys.argv[2:]))
    json.dump(sanitize(sys.argv[1]), open(sys.argv[2], "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"written {sys.argv[2]}")
