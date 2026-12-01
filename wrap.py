"""Builds index.html (the full web page) from page.html, the same page the Claude artifact uses.
Usage: python3 wrap.py   (run from the repo root). Set the site's address in SITE_URL to get a link preview image."""
import os
here = os.path.dirname(os.path.abspath(__file__))
page = open(os.path.join(here, "page.html"), encoding="utf-8").read()
site = ""
p = os.path.join(here, "SITE_URL")
if os.path.exists(p): site = open(p).read().strip().rstrip("/")
desc = "The weekly recap of the ZBT dynasty league: the big storyline, every game, trade grades, the power poll and title odds."
og_img = f'<meta property="og:image" content="{site}/og-image.png">\n<meta property="og:url" content="{site}/">\n' if site else ""
head = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="{desc}">
<meta property="og:title" content="ZBT DYNASTY Y3 RECAP">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
{og_img}<meta name="theme-color" content="#0f1522">
<link rel="icon" href="logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="og-image.png">
<style>:root{{color-scheme:dark;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}body{{margin:0;font:14px system-ui,sans-serif}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
</head><body>
"""
open(os.path.join(here, "index.html"), "w", encoding="utf-8").write(head + page + "\n</body></html>\n")
print("index.html built", "with" if site else "without", "preview image")
