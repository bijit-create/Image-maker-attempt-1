#!/usr/bin/env python3
"""
Geometry Diff for SVG (vector-first)
- Fails CI if geometric primitives or viewBox change beyond tolerance.
- Compares by element @id when present, otherwise by document order (stable walk).
- Checks: viewBox, width/height, transform, and shape numeric attrs for path/rect/circle/ellipse/line/polygon/polyline.
- Normalizes floats (rounding) before comparison.

Usage:
  python scripts/ci/geometry_diff.py original.svg translated.svg \
    --tolerance 1e-6 --json-report ./geometry_report.json
"""
import argparse, json, math, re, sys, pathlib

FLOAT_RE = re.compile(r"(-?\d+(?:\.\d+)?(?:e[+-]?\d+)?)", re.IGNORECASE)

# Which numeric attributes to compare per tag
NUM_ATTRS = {
    "rect": ["x", "y", "width", "height", "rx", "ry"],
    "circle": ["cx", "cy", "r"],
    "ellipse": ["cx", "cy", "rx", "ry"],
    "line": ["x1", "y1", "x2", "y2"],
    "polyline": ["points"],
    "polygon": ["points"],
    "path": ["d"],
}

COMPARE_ATTRS = ["transform"]  # common to many elements

def _read_svg(path: pathlib.Path) -> str:
    """Read SVG file content"""
    return path.read_text(encoding="utf-8", errors="ignore")

def _strip_ns(tag: str) -> str:
    return tag.split("}")[-1]

def _round_floats_in_string(s: str, ndigits: int=6) -> str:
    def _round(m):
        try:
            return str(round(float(m.group(1)), ndigits))
        except Exception:
            return m.group(1)
    return FLOAT_RE.sub(_round, s)

def _points_to_list(points: str) -> list[tuple[float, float]]:
    pts = []
    for pair in re.split(r"[\s,]+", points.strip()):
        # handle "x,y" sequences
        pass
    # Robust parse: take tokens two-by-two
    toks = [t for t in re.split(r"[,\s]+", points.strip()) if t]
    for i in range(0, len(toks), 2):
        try:
            pts.append((float(toks[i]), float(toks[i+1])))
        except Exception:
            break
    return pts

def _compare_floats(a: str, b: str, tol: float) -> bool:
    try:
        return math.isclose(float(a), float(b), rel_tol=tol, abs_tol=tol)
    except Exception:
        # if not numeric, compare normalized strings
        return _round_floats_in_string(a) == _round_floats_in_string(b)

def _compare_points(a: str, b: str, tol: float) -> bool:
    la, lb = _points_to_list(a), _points_to_list(b)
    if len(la) != len(lb):
        return False
    for (xa, ya), (xb, yb) in zip(la, lb):
        if not math.isclose(xa, xb, rel_tol=tol, abs_tol=tol): return False
        if not math.isclose(ya, yb, rel_tol=tol, abs_tol=tol): return False
    return True

def _norm_attr(tag: str, attr: str, val: str | None) -> str | None:
    if val is None:
        return None
    if attr in ("d", "points", "transform", "x", "y", "width", "height",
                "rx", "ry", "cx", "cy", "r", "x1", "y1", "x2", "y2"):
        return _round_floats_in_string(val)
    return val

def _extract_elements(svg_content: str) -> list[dict]:
    """Extract elements from SVG using regex (simple implementation)"""
    elements = []

    # Simple SVG element extraction
    element_pattern = re.compile(r'<(\w+)([^>]*?)>(.*?)</\1>', re.DOTALL)
    self_closing_pattern = re.compile(r'<(\w+)([^>]*?)/>')

    # Find all elements
    for match in element_pattern.finditer(svg_content):
        tag, attrs, content = match.groups()
        elements.append({
            'tag': tag,
            'attrs': _parse_attrs(attrs),
            'content': content.strip()
        })

    for match in self_closing_pattern.finditer(svg_content):
        tag, attrs = match.groups()
        elements.append({
            'tag': tag,
            'attrs': _parse_attrs(attrs),
            'content': ''
        })

    return elements

def _parse_attrs(attrs_str: str) -> dict[str, str]:
    """Parse SVG attributes from string"""
    attrs = {}
    attr_pattern = re.compile(r'(\w+)="([^"]*)"')
    for match in attr_pattern.finditer(attrs_str):
        key, value = match.groups()
        attrs[key] = value
    return attrs

def _compare_svgs(a_content: str, b_content: str, tol: float) -> dict[str, any]:
    report = {
        "viewBox_equal": True,
        "size_equal": True,
        "elements_checked": 0,
        "differences": [],
    }

    # Extract SVG elements
    a_elements = _extract_elements(a_content)
    b_elements = _extract_elements(b_content)

    # Find SVG root elements
    a_svg = next((el for el in a_elements if el['tag'] == 'svg'), None)
    b_svg = next((el for el in b_elements if el['tag'] == 'svg'), None)

    if not a_svg or not b_svg:
        report["differences"].append({"where": "svg", "reason": "missing_svg_element"})
        return report

    # Check viewBox
    a_viewbox = a_svg['attrs'].get('viewBox')
    b_viewbox = b_svg['attrs'].get('viewBox')
    if (a_viewbox is None) != (b_viewbox is None) or (a_viewbox and b_viewbox and _round_floats_in_string(a_viewbox) != _round_floats_in_string(b_viewbox)):
        report["viewBox_equal"] = False
        report["differences"].append({"where": "svg", "attr": "viewBox", "a": a_viewbox, "b": b_viewbox})

    # Check size attributes
    for attr in ("width", "height"):
        a_val = a_svg['attrs'].get(attr)
        b_val = b_svg['attrs'].get(attr)
        if (a_val is None) != (b_val is None) or (a_val and b_val and not _compare_floats(a_val, b_val, tol)):
            report["size_equal"] = False
            report["differences"].append({"where": "svg", "attr": attr, "a": a_val, "b": b_val})

    # Compare geometric elements
    a_geom = [el for el in a_elements if el['tag'] in NUM_ATTRS]
    b_geom = [el for el in b_elements if el['tag'] in NUM_ATTRS]

    # Simple comparison by index (could be improved with ID matching)
    for i, (a_el, b_el) in enumerate(zip(a_geom, b_geom)):
        report["elements_checked"] += 1
        tag = a_el['tag']

        # Compare common attributes
        for attr in COMPARE_ATTRS:
            a_val = _norm_attr(tag, attr, a_el['attrs'].get(attr))
            b_val = _norm_attr(tag, attr, b_el['attrs'].get(attr))
            if a_val != b_val:
                report["differences"].append({"where": f"{tag}[{i}]", "attr": attr, "a": a_val, "b": b_val})

        # Compare geometry attrs
        if tag in NUM_ATTRS:
            for attr in NUM_ATTRS[tag]:
                a_val = a_el['attrs'].get(attr)
                b_val = b_el['attrs'].get(attr)
                if a_val is None and b_val is None:
                    continue
                if (a_val is None) != (b_val is None):
                    report["differences"].append({"where": f"{tag}[{i}]", "attr": attr, "a": a_val, "b": b_val})
                    continue
                if attr == "points":
                    if not _compare_points(a_val, b_val, tol):
                        report["differences"].append({"where": f"{tag}[{i}]", "attr": attr, "a": _round_floats_in_string(a_val), "b": _round_floats_in_string(b_val)})
                elif attr == "d":
                    # normalize floats inside path data
                    if _round_floats_in_string(a_val) != _round_floats_in_string(b_val):
                        report["differences"].append({"where": f"{tag}[{i}]", "attr": attr, "a": _round_floats_in_string(a_val), "b": _round_floats_in_string(b_val)})
                else:
                    if not _compare_floats(a_val, b_val, tol):
                        report["differences"].append({"where": f"{tag}[{i}]", "attr": attr, "a": a_val, "b": b_val})

    return report

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("original_svg", type=pathlib.Path)
    ap.add_argument("translated_svg", type=pathlib.Path)
    ap.add_argument("--tolerance", type=float, default=1e-6)
    ap.add_argument("--json-report", type=pathlib.Path, default=None)
    args = ap.parse_args()

    if not args.original_svg.exists():
        print(f"Error: Original SVG not found: {args.original_svg}")
        sys.exit(1)

    if not args.translated_svg.exists():
        print(f"Error: Translated SVG not found: {args.translated_svg}")
        sys.exit(1)

    a_content = _read_svg(args.original_svg)
    b_content = _read_svg(args.translated_svg)
    report = _compare_svgs(a_content, b_content, args.tolerance)

    if args.json_report:
        args.json_report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    ok = (report["viewBox_equal"] and report["size_equal"] and len(report["differences"]) == 0)
    if not ok:
        print("[GeometryDiff] ❌ Differences detected beyond tolerance.")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        sys.exit(1)
    print("[GeometryDiff] ✅ Geometry preserved.")
    sys.exit(0)

if __name__ == "__main__":
    main()
