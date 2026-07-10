# -*- coding: utf-8 -*-
"""Repair legacy slug drift across source, bilingual, and summary artifacts.

The migration treats the bilingual stem as canonical, then renames linked source
and summary files. It mutates filenames and front matter unless ``--dry-run`` is
set; it is not part of normal ingest.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

from config import DIR_BILINGUAL, DIR_EXTRACT_CACHE, DIR_SOURCE, DIR_SUMMARIES

SRC = DIR_SOURCE
BIL = DIR_BILINGUAL
SUM = DIR_SUMMARIES
CACHE = DIR_EXTRACT_CACHE

SourceRename = tuple[Path, Path, Path]
SummaryRename = tuple[Path, Path, str]


def slugify(name: str, max_len: int = 120) -> str:
    """Mirror ingest slug rules without importing its PyMuPDF dependency."""

    stem = name
    for ext in (
        ".pdf",
        ".jpg",
        ".jpeg",
        ".png",
        ".webp",
        ".md",
        ".PDF",
        ".JPG",
        ".JPEG",
        ".PNG",
    ):
        if stem.lower().endswith(ext.lower()):
            stem = stem[: -len(ext)]
            break
    stem = unicodedata.normalize("NFKC", stem)
    stem = re.sub(r"[^\w\s\-\u2014\uFF08\uFF09().,&+]", " ", stem, flags=re.UNICODE)
    stem = re.sub(r"\s+", "-", stem.strip())
    stem = re.sub(r"-+", "-", stem)
    if len(stem) > max_len:
        stem = stem[:max_len].rstrip("-")
    return stem or "report"


def parse_fm_field(text: str, field: str) -> str | None:
    """Read one field from leading front matter."""

    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    for line in text[3:end].split("\n"):
        if line.startswith(field + ":"):
            return line.split(":", 1)[1].strip()
    return None


def set_fm_source(text: str, new_source: str) -> str:
    """Replace the front-matter source field while preserving the body."""

    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    block = text[3:end]
    lines: list[str] = []
    for line in block.split("\n"):
        if line.startswith("source:"):
            lines.append(f"source: {new_source}")
        else:
            lines.append(line)
    return "---" + "\n".join(lines) + text[end:]


def plan_source_renames() -> list[SourceRename]:
    """Plan source renames required by canonical bilingual stems."""

    renames: list[SourceRename] = []
    for bf in sorted(BIL.glob("*-Bilingual.md")):
        text = bf.read_text(encoding="utf-8")
        src_name = parse_fm_field(text, "source")
        if not src_name:
            continue
        bil_stem = bf.stem.removesuffix("-Bilingual")
        canon_from_src = slugify(src_name)
        if bil_stem == canon_from_src:
            continue
        src_path = SRC / src_name
        if not src_path.exists():
            print(f"  skip (source missing): {src_name}")
            continue
        ext = src_path.suffix
        new_src = SRC / f"{bil_stem}{ext}"
        if new_src.exists() and new_src.resolve() != src_path.resolve():
            print(f"  CONFLICT source target exists: {new_src.name}")
            continue
        renames.append((src_path, new_src, bf))
    return renames


def plan_summary_renames() -> list[SummaryRename]:
    """Plan summary renames and normalized bilingual references."""

    renames: list[SummaryRename] = []
    for sf in sorted(SUM.glob("*-Summary.md")):
        text = sf.read_text(encoding="utf-8")
        bil_ref = parse_fm_field(text, "source")
        if not bil_ref:
            continue
        bil_stem = bil_ref.removesuffix("-Bilingual.md")
        sum_stem = sf.stem.removesuffix("-Summary")
        target_bil_ref = f"{bil_stem}-Bilingual.md"
        if sum_stem != bil_stem or bil_ref != target_bil_ref:
            new_sf = SUM / f"{bil_stem}-Summary.md"
            if new_sf.exists() and new_sf.resolve() != sf.resolve():
                print(f"  CONFLICT summary target exists: {new_sf.name}")
                continue
            renames.append((sf, new_sf, target_bil_ref))
    return renames


def print_plan(
    src_renames: list[SourceRename], sum_renames: list[SummaryRename]
) -> None:
    """Print the planned mutations in their execution order."""

    print(f"Source renames: {len(src_renames)}")
    for old, new, _ in src_renames:
        print(f"  {old.name}")
        print(f"    -> {new.name}")
    print(f"Summary renames/updates: {len(sum_renames)}")
    for old, new, _ in sum_renames:
        if old.name != new.name:
            print(f"  {old.name}")
            print(f"    -> {new.name}")


def apply_source_renames(renames: list[SourceRename]) -> None:
    """Rename source files and synchronize linked metadata and cache names."""

    for old, new, bf in renames:
        old.rename(new)
        text = bf.read_text(encoding="utf-8")
        bf.write_text(set_fm_source(text, new.name), encoding="utf-8")

        # The extraction cache is keyed by the bilingual stem after migration.
        bil_stem = bf.stem.removesuffix("-Bilingual")
        for jp in CACHE.glob("*_extracted_pages.json"):
            if jp.stem.startswith(bil_stem):
                break
        else:
            old_json = CACHE / f"{slugify(old.name)}_extracted_pages.json"
            new_json = CACHE / f"{bil_stem}_extracted_pages.json"
            if old_json.exists() and not new_json.exists():
                old_json.rename(new_json)


def apply_summary_renames(renames: list[SummaryRename]) -> None:
    """Rename summaries and synchronize their bilingual references."""

    for old, new, bil_ref in renames:
        text = old.read_text(encoding="utf-8")
        text = set_fm_source(text, bil_ref)
        if old.resolve() != new.resolve():
            new.write_text(text, encoding="utf-8")
            old.unlink()
        else:
            old.write_text(text, encoding="utf-8")


def main(*, dry_run: bool = False) -> None:
    """Plan the migration, print it, and apply it unless dry-run is set."""

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    src_renames = plan_source_renames()
    sum_renames = plan_summary_renames()
    print_plan(src_renames, sum_renames)

    if dry_run:
        print("\n(dry run — no changes written)")
        return

    apply_source_renames(src_renames)
    apply_summary_renames(sum_renames)
    print("\nDone.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Repair legacy corpus slug drift")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print planned mutations without writing files",
    )
    args = parser.parse_args()
    main(dry_run=args.dry_run)
