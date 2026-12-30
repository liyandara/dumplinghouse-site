#!/usr/bin/env python3
"""Writes the date of each page's last committed change into sitemap.xml.
Run after committing page changes:  python3 tools/sitemap_dates.py"""
import datetime, pathlib, re, subprocess
R = pathlib.Path(__file__).resolve().parent.parent
def date(f):
    if subprocess.run(["git", "status", "--porcelain", "--", f], cwd=R, capture_output=True, text=True).stdout.strip():
        return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5.5)).strftime("%Y-%m-%d")
    t = subprocess.run(["git", "log", "-1", "--format=%ct", "--", f], cwd=R, capture_output=True, text=True).stdout.strip()
    return (datetime.datetime.fromtimestamp(int(t), datetime.timezone.utc) + datetime.timedelta(hours=5.5)).strftime("%Y-%m-%d")
p = R / "sitemap.xml"; s = p.read_text()
def fix(m):
    f = m[1].removeprefix("https://dumplinghouse.lk/") or "index.html"
    return f"<loc>{m[1]}</loc><lastmod>{date(f)}</lastmod>" if (R / f).exists() else m[0]
s = re.sub(r"<loc>([^<]+)</loc>(?:\s*<lastmod>[^<]*</lastmod>)?", fix, s)
p.write_text(s); print(s.count("<lastmod>"), "pages dated")
