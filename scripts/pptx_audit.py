#!/usr/bin/env python3
"""Audit PPTX structure and commercial readiness."""

from __future__ import annotations

import argparse
import json
import re
import tempfile
import zipfile
from pathlib import Path


def audit(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(path)
    with zipfile.ZipFile(path) as zf:
        names = zf.namelist()
        slide_files = sorted([n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n)])
        notes = [n for n in names if n.startswith("ppt/notesSlides/")]
        media = [n for n in names if n.startswith("ppt/media/")]
        layouts = [n for n in names if n.startswith("ppt/slideLayouts/")]
        masters = [n for n in names if n.startswith("ppt/slideMasters/")]
        text_runs = 0
        for name in slide_files:
            text_runs += len(re.findall(rb"<a:t>", zf.read(name)))
        risks = []
        if len(slide_files) > 0 and text_runs / max(len(slide_files), 1) > 18:
            risks.append("text-heavy deck; review visual density")
        if not media and len(slide_files) > 3:
            risks.append("no media assets detected; may look too plain")
        return {
            "brand": "NexaForgeLab",
            "homepage": "https://www.deeplab.im/",
            "path": str(path),
            "valid_zip": True,
            "slide_count": len(slide_files),
            "notes_count": len(notes),
            "media_count": len(media),
            "layout_count": len(layouts),
            "master_count": len(masters),
            "text_runs": text_runs,
            "risks": risks,
            "commercial_checks": [
                "render slide thumbnails before delivery",
                "check text overflow and overlapping objects",
                "verify fonts, notes, media, animations, and exported PDF",
            ],
        }


def create_sample(path: Path) -> None:
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("ppt/presentation.xml", "<p:presentation xmlns:p=\"http://schemas.openxmlformats.org/presentationml/2006/main\"/>")
        zf.writestr("ppt/slides/slide1.xml", "<p:sld xmlns:p=\"http://schemas.openxmlformats.org/presentationml/2006/main\" xmlns:a=\"http://schemas.openxmlformats.org/drawingml/2006/main\"><a:t>NexaForgeLab</a:t></p:sld>")


def self_test() -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "sample.pptx"
        create_sample(path)
        report = audit(path)
        return {"passed": report["slide_count"] == 1 and report["text_runs"] == 1, "report": report}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pptx", nargs="?")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    result = self_test() if args.self_test else audit(Path(args.pptx).expanduser())
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if result.get("passed", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

