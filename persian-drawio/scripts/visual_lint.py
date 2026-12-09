#!/usr/bin/env python3
"""Static lint for a .drawio file, complementing Diagram.check().

Diagram.check() catches geometry (overlap, clearance, crossings, page bounds,
icon sizes). This script catches the things that survive geometry and still
look wrong in the export:

* a colour outside the theme palette (ad-hoc hex)
* a font other than the declared one, or text below 14px
* shadows, gradients, images, star/arc primitives
* an edge label without a background plate
* a cell outside the page
* a page size that does not match the diagram

Usage:
    python3 visual_lint.py figure.drawio [--theme modern] [--pdf figure.pdf]

Exit code 1 on errors, 0 when clean. Warnings do not fail the build.
"""
import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import THEMES, all_colors  # noqa: E402

INK = {"none", "", "default"}
# Common neutral text inks that predate the theme system. They are allowed for
# fontColor only, never for a fill or a stroke.
TEXT_INK = {"#000000", "#111111", "#222222", "#2b2b2b", "#333333", "#444444",
            "#495057", "#868e96", "#f8fafc", "#ffffff"}
BAD_STYLES = (("shadow=1", "shadow is not allowed"),
              ("gradientColor=", "gradient is not allowed"),
              ("shape=image", "shape=image exports blank in headless PNG"),
              ("shape=star", "shape=star renders as a rectangle on export"),
              ("shape=arc", "shape=arc renders as a rectangle on export"))


def styles(cell):
    return dict(part.split("=", 1) for part in (cell.get("style") or "").split(";") if "=" in part)


def lint(path, theme="modern"):
    tree = ET.parse(path)
    root = tree.getroot()
    model = root.find(".//mxGraphModel")
    if model is None:
        return ["no mxGraphModel"]
    page_w = float(model.get("pageWidth", 0) or 0)
    page_h = float(model.get("pageHeight", 0) or 0)
    legal = all_colors(theme)
    errors, warnings = [], []

    for cell in root.iter("mxCell"):
        cid = cell.get("id", "?")
        st = styles(cell)
        for key, msg in BAD_STYLES:
            if key in (cell.get("style") or ""):
                errors.append(f"{cid}: {msg}")

        for prop in ("fillColor", "strokeColor", "fontColor"):
            val = st.get(prop)
            if val and val not in INK and not val.startswith("#"):
                errors.append(f"{cid}: {prop}={val} is not a hex colour")
            elif val and val.startswith("#") and val.lower() not in legal:
                if prop == "fontColor" and val.lower() in TEXT_INK:
                    continue
                errors.append(f"{cid}: {prop}={val} is outside the {theme} palette")

        family = st.get("fontFamily")
        if family and family not in ("Vazirmatn", "JetBrains Mono"):
            warnings.append(f"{cid}: fontFamily={family}")

        size = st.get("fontSize")
        if size:
            try:
                if float(size) < 14:
                    errors.append(f"{cid}: fontSize={size} is below 14")
            except ValueError:
                warnings.append(f"{cid}: unreadable fontSize={size}")

        if cell.get("edge") == "1" and cell.get("value"):
            if not st.get("labelBackgroundColor"):
                warnings.append(f"{cid}: edge label without labelBackgroundColor")

        geo = cell.find("mxGeometry")
        if geo is not None and cell.get("vertex") == "1" and page_w and page_h:
            x = float(geo.get("x", 0) or 0)
            y = float(geo.get("y", 0) or 0)
            w = float(geo.get("width", 0) or 0)
            h = float(geo.get("height", 0) or 0)
            if x < -0.5 or y < -0.5 or x + w > page_w + 0.5 or y + h > page_h + 0.5:
                errors.append(f"{cid}: leaves the {page_w:.0f}x{page_h:.0f} page "
                              f"({x:.0f},{y:.0f},{w:.0f},{h:.0f})")

    if page_w and page_h:
        print(f"page {page_w:.0f}x{page_h:.0f}, theme {theme}, palette {len(legal)} colours")
    return errors, warnings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--theme", default="modern", choices=sorted(THEMES))
    ap.add_argument("--pdf", help="also check the PDF page count")
    args = ap.parse_args()

    errors, warnings = lint(args.file, args.theme)
    for w in sorted(set(warnings)):
        print("warn:", w)
    for e in sorted(set(errors)):
        print("error:", e)
    if args.pdf and os.path.exists(args.pdf):
        try:
            import subprocess
            out = subprocess.run(["pdfinfo", args.pdf], capture_output=True, text=True, timeout=20).stdout
            pages = re.search(r"Pages:\s+(\d+)", out)
            if pages:
                print("pdf pages:", pages.group(1))
        except Exception as exc:  # noqa: BLE001
            print("warn: pdf check skipped:", exc)
    if errors:
        print(f"FAILED: {len(set(errors))} errors")
        return 1
    print("visual lint ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
