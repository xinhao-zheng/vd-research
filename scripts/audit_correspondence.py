# -*- coding: utf-8 -*-
"""Report missing and broken links across the three corpus layers.

This utility checks file-level references. It does not validate claim-level
evidence or prove reference uniqueness.
"""

from __future__ import annotations

import re
from pathlib import Path

from config import DIR_BILINGUAL, DIR_SOURCE, DIR_SUMMARIES, ROOT

OUTPUT_PATH = ROOT / "_audit_report.md"
SOURCE_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png", ".webp"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
LEGACY_BATCH_PREFIX = "20260626_"


def field(text: str, key: str) -> str | None:
    """Read the first line-shaped ``key: value`` field from text."""

    m = re.search(rf"^{key}:\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def source_files() -> list[Path]:
    """Return supported source artifacts in filename order."""

    return sorted(
        f
        for f in DIR_SOURCE.iterdir()
        if f.is_file() and f.suffix.lower() in SOURCE_EXTENSIONS
    )


def bilingual_by_source() -> dict[str, str]:
    """Map each declared source filename to its bilingual artifact."""

    bi_by_src: dict[str, str] = {}
    for bf in DIR_BILINGUAL.glob("*-Bilingual.md"):
        s = field(bf.read_text(encoding="utf-8")[:4000], "source")
        if s:
            bi_by_src[s] = bf.name
    return bi_by_src


def summaries_by_bilingual() -> tuple[dict[str, list[str]], list[tuple[str, str]]]:
    """Map valid bilingual references and collect broken summary references."""

    sum_by_bi: dict[str, list[str]] = {}
    bad_sums: list[tuple[str, str]] = []
    for sf in DIR_SUMMARIES.glob("*-Summary.md"):
        ref = field(sf.read_text(encoding="utf-8"), "source")
        if not ref:
            bad_sums.append((sf.name, "NO source: in YAML"))
        elif not (DIR_BILINGUAL / ref).exists():
            bad_sums.append((sf.name, ref))
        else:
            sum_by_bi.setdefault(ref, []).append(sf.name)
    return sum_by_bi, bad_sums


def append_legacy_batch_details(
    lines: list[str],
    src_files: list[Path],
    bi_by_src: dict[str, str],
    sum_by_bi: dict[str, list[str]],
) -> None:
    """Append the original 20260626 batch view without changing report format."""

    lines.extend(["", "## 20260626 明细"])
    for f in sorted(src_files, key=lambda x: x.name):
        if not f.name.startswith(LEGACY_BATCH_PREFIX):
            continue
        kind = "IMG" if f.suffix.lower() in IMAGE_EXTENSIONS else "PDF"
        bi = bi_by_src.get(f.name)
        if not bi:
            status = "FAIL"
            lines.append(f"- **[{status}]** [{kind}] `{f.name}`")
            continue
        sums = sum_by_bi.get(bi, [])
        status = "OK" if sums else "NO-SUM"
        lines.append(f"- **[{status}]** [{kind}] `{f.name}`")
        lines.append(f"  - bi: `{bi}`")
        if sums:
            lines.append(f"  - sum: `{sums[0]}`")


def main() -> None:
    """Build the correspondence report and replace its prior copy."""

    src_files = source_files()
    src_names = {f.name for f in src_files}
    bi_by_src = bilingual_by_source()
    sum_by_bi, bad_sums = summaries_by_bilingual()

    miss_bi = [f for f in src_files if f.name not in bi_by_src]
    miss_sum = [(s, bi) for s, bi in bi_by_src.items() if bi not in sum_by_bi]
    orphan_bi = [(bi, s) for s, bi in bi_by_src.items() if s not in src_names]

    lines = [
        "# Audit: source-pdfs ↔ bilingual ↔ summaries",
        "",
        "| 目录 | 数量 |",
        "| --- | --- |",
        f"| source-pdfs | {len(src_files)} |",
        f"| bilingual-transcripts | {len(list(DIR_BILINGUAL.glob('*-Bilingual.md')))} |",
        f"| report-summaries | {len(list(DIR_SUMMARIES.glob('*-Summary.md')))} |",
        "",
        f"## 源文件缺 bilingual ({len(miss_bi)})",
    ]
    for f in miss_bi:
        kind = f.suffix[1:].upper()
        lines.append(f"- [{kind}] `{f.name}`")

    lines.extend(["", f"## 有 bilingual 但缺 summary ({len(miss_sum)})"])
    for s, bi in miss_sum:
        lines.append(f"- `{s}` → `{bi}`")

    lines.extend(["", f"## Summary 指向问题 ({len(bad_sums)})"])
    for name, ref in bad_sums:
        lines.append(f"- `{name}` → `{ref}`")

    lines.extend(["", f"## bilingual source 无对应源文件 ({len(orphan_bi)})"])
    for bi, s in orphan_bi:
        lines.append(f"- `{bi}` source=`{s}`")

    append_legacy_batch_details(lines, src_files, bi_by_src, sum_by_bi)

    OUTPUT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")
    print(
        f"miss_bi={len(miss_bi)} miss_sum={len(miss_sum)} bad_sums={len(bad_sums)} orphan_bi={len(orphan_bi)}"
    )


if __name__ == "__main__":
    main()
