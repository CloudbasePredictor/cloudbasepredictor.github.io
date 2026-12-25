#!/usr/bin/env python3
"""Writes the landing page in every language from template.html and <lang>.json.

Run from anywhere: python3 tools/landing/build.py
Output: site/landing/index.html (English), site/landing/<lang>/index.html for the others.
With --check it writes nothing and fails if a committed page is out of date.
"""
import html
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent.parent / "site" / "landing"
SITE = "https://cloudbasepredictor.github.io/landing/"
LANGS = ["en", "ru", "de"]  # the first one is the default and lives at /landing/
SWITCHER_ORDER = ["en", "de", "ru"]  # as on heyvasily.com
ATTRIBUTE_KEYS = {"title", "og_title", "description", "og_image_alt", "nav_label", "foehn_go"}


def page_dir(lang):
    return "" if lang == LANGS[0] else f"{lang}/"


def render(template, lang, strings):
    root = "" if lang == LANGS[0] else "../"
    # Texts that go into attributes are escaped; the others may hold markup such as links.
    values = {k: html.escape(v) if k in ATTRIBUTE_KEYS or k.startswith("alt_") else v for k, v in strings[lang].items()}
    values.update(
        lang=lang,
        r=root,
        site=SITE,
        canonical=SITE + page_dir(lang),
        hreflang="\n".join(
            [f'<link rel="alternate" hreflang="{l}" href="{SITE}{page_dir(l)}">' for l in LANGS]
            + [f'<link rel="alternate" hreflang="x-default" href="{SITE}">']
        ),
        og_alternates="\n".join(
            f'<meta property="og:locale:alternate" content="{strings[l]["og_locale"]}">'
            for l in LANGS
            if l != lang
        ),
        switcher="".join(
            f'<a href="{root}{page_dir(l)}?lang={l}" hreflang="{l}" lang="{l}"'
            f' title="{html.escape(strings[l]["lang_name"])}"'
            + (' aria-current="page"' if l == lang else "")
            + f">{l.upper()}</a>"
            for l in SWITCHER_ORDER
        ),
    )
    used = set()

    def sub(match):
        key = match.group(1)
        if key not in values:
            sys.exit(f"{lang}: missing key {key}")
        used.add(key)
        return values[key]

    out = re.sub(r"\{\{(\w+)\}\}", sub, template)
    unused = set(strings[lang]) - used - {"lang_name", "og_locale"}
    if unused:
        sys.exit(f"{lang}: unused keys {sorted(unused)}")
    return out


def main():
    check = "--check" in sys.argv[1:]
    template = (HERE / "template.html").read_text(encoding="utf-8")
    strings = {l: json.loads((HERE / f"{l}.json").read_text(encoding="utf-8")) for l in LANGS}
    keys = set(strings[LANGS[0]])
    for l in LANGS[1:]:
        if set(strings[l]) != keys:
            sys.exit(f"{l}: keys differ from {LANGS[0]}: {sorted(set(strings[l]) ^ keys)}")
    stale = []
    for l in LANGS:
        target = OUT / page_dir(l) / "index.html"
        text = render(template, l, strings)
        if check:
            if not target.exists() or target.read_text(encoding="utf-8") != text:
                stale.append(str(target))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        print(f"wrote {target}")
    if stale:
        sys.exit("out of date, run tools/landing/build.py: " + ", ".join(stale))


main()
