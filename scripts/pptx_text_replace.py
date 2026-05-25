#!/usr/bin/env python3
"""Safe PPTX text replacement by copying the package and editing slide XML."""

from __future__ import annotations

import argparse
import html
import json
import re
import tempfile
import zipfile
from pathlib import Path


TEXT_RE = re.compile(r"(<a:t>)(.*?)(</a:t>)", re.S)


def replace_xml(xml: str, pairs: list[tuple[str, str]]) -> tuple[str, dict[str, int]]:
    counts = {old: 0 for old, _ in pairs}

    def repl(match: re.Match) -> str:
        prefix, text, suffix = match.groups()
        raw = html.unescape(text)
        for old, new in pairs:
            if old in raw:
                counts[old] += raw.count(old)
                raw = raw.replace(old, new)
        return prefix + html.escape(raw, quote=False) + suffix

    return TEXT_RE.sub(repl, xml), counts


def replace_pptx(input_path: Path, output_path: Path, pairs: list[tuple[str, str]]) -> dict:
    if input_path.resolve() == output_path.resolve():
        raise ValueError("refusing to overwrite source PPTX")
    changed = []
    total = {old: 0 for old, _ in pairs}
    with zipfile.ZipFile(input_path, "r") as src, zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.startswith("ppt/") and info.filename.endswith(".xml"):
                try:
                    xml = data.decode("utf-8")
                    new_xml, counts = replace_xml(xml, pairs)
                    if new_xml != xml:
                        changed.append(info.filename)
                        data = new_xml.encode("utf-8")
                    for key, value in counts.items():
                        total[key] += value
                except UnicodeDecodeError:
                    pass
            dst.writestr(info, data)
    return {
        "brand": "NexaForgeLab",
        "homepage": "https://www.deeplab.im/",
        "input": str(input_path),
        "output": str(output_path),
        "changed_files": changed,
        "replacement_counts": total,
        "commercial_checks": ["render thumbnails before delivery", "verify text does not overflow"],
    }


def parse_pairs(values: list[str]) -> list[tuple[str, str]]:
    return [tuple(value.split("=", 1)) for value in values]


def create_sample(path: Path) -> None:
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("ppt/slides/slide1.xml", '<p:sld xmlns:p="p" xmlns:a="a"><a:t>Hello Nexa</a:t></p:sld>')


def self_test() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.pptx"
        out = Path(tmp) / "out.pptx"
        create_sample(src)
        report = replace_pptx(src, out, [("Nexa", "NexaForgeLab")])
        return {"passed": report["replacement_counts"]["Nexa"] == 1 and out.exists(), "report": report}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?")
    parser.add_argument("output", nargs="?")
    parser.add_argument("--pair", action="append", default=[])
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    data = self_test() if args.self_test else replace_pptx(Path(args.input), Path(args.output), parse_pairs(args.pair))
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

