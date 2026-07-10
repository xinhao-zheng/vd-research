# -*- coding: utf-8 -*-
"""Merge supplied page translations into a bilingual artifact.

The input JSON supplies optional metadata and a page-number mapping. This module
writes no translation of its own and does not prove that every target block is
complete; it applies supplied text.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from bilingual import load_meta_from_bilingual
from config import DIR_BILINGUAL, DIR_EXTRACT_CACHE

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TRANSLATION_STATUS = "professional human-quality retranslation"


def parse_pages(md_text: str) -> list[dict]:
    """Parse page-numbered EN/ZH blocks from a bilingual artifact."""

    pages: list[dict] = []
    blocks = re.split(r"(?=<!-- PDF Page \d+ -->)", md_text)
    for block in blocks:
        m = re.search(r"<!-- PDF Page (\d+) -->", block)
        if not m:
            continue
        page_num = int(m.group(1))
        en_m = re.search(r"\*\*EN\*\*\s*\n\s*\n(.*?)\n\s*\n\*\*ZH\*\*", block, re.S)
        zh_m = re.search(r"\*\*ZH\*\*\s*\n\s*\n(.*?)\n\s*\n---", block, re.S)
        en_raw = en_m.group(1).strip() if en_m else ""
        zh_raw = zh_m.group(1).strip() if zh_m else ""
        en = (
            ""
            if en_raw.startswith("*[No EN")
            else en_raw.lstrip("> ").replace("\n> ", "\n").strip("> ")
        )
        zh = (
            ""
            if zh_raw.startswith("*[No ZH")
            else zh_raw.lstrip("> ").replace("\n> ", "\n").strip("> ")
        )
        pages.append({"page": page_num, "en": en, "zh": zh})
    return pages


def apply_translations(
    bf: Path, translations: dict[int, dict], *, meta_updates: dict | None = None
) -> None:
    """Merge supplied page translations and replace the bilingual artifact."""

    meta = load_meta_from_bilingual(bf)
    extraction_note = None
    if meta_updates:
        extraction_note = meta_updates.pop("extraction", None)
        meta.update(meta_updates)
    meta["translation"] = TRANSLATION_STATUS
    pages = parse_pages(bf.read_text(encoding="utf-8"))
    for p in pages:
        n = p["page"]
        if n not in translations:
            continue
        t = translations[n]
        if "en" in t and t["en"]:
            p["en"] = t["en"]
        if "zh" in t and t["zh"]:
            p["zh"] = t["zh"]
    from bilingual import build_bilingual_md

    bf.write_text(
        build_bilingual_md(meta, pages, extraction_note=extraction_note),
        encoding="utf-8",
    )


def load_extract(slug: str) -> list[dict]:
    """Load the extraction cache paired with a slug."""

    jp = DIR_EXTRACT_CACHE / f"{slug}_extracted_pages.json"
    return json.loads(jp.read_text(encoding="utf-8"))


def fill_from_extract(
    bf: Path, slug: str, lang: str, translations: dict[int, dict]
) -> None:
    """Seed missing source-language blocks from the extraction cache."""

    extracted = load_extract(slug)
    for row in extracted:
        n = row["page"]
        text = row.get("text", "").strip()
        if not text or (len(text) < 20 and not re.search(r"[\u4e00-\u9fff]", text)):
            continue
        if n not in translations:
            translations[n] = {}
        if lang == "en":
            translations[n].setdefault("en", text)
        else:
            translations[n].setdefault("zh", text)


def main(slug: str, trans_json: Path) -> None:
    """Apply one translation payload to its paired bilingual artifact."""

    bf = DIR_BILINGUAL / f"{slug}-Bilingual.md"
    data = json.loads(trans_json.read_text(encoding="utf-8"))
    translations = {int(k): v for k, v in data.get("pages", {}).items()}
    meta_updates = data.get("meta", {})
    src = meta_updates.get("source_language") or load_meta_from_bilingual(bf).get(
        "source_language", "en"
    )
    fill_from_extract(bf, slug, src, translations)
    apply_translations(bf, translations, meta_updates=meta_updates)
    print(f"Updated {bf.name} ({len(translations)} pages translated)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: apply_retranslations.py <slug> <translations.json>")
        sys.exit(1)
    main(sys.argv[1], Path(sys.argv[2]))
