"""Minimal .drawio builder with a geometry self-check.

Usable as a small library: `from diagram import Diagram`. See aesthetics.md §9.2
for a worked snippet. Run the check before every export.

Why: hand-placed diagrams kept shipping edges that ran through boxes or
overlapped each other. Every edge now declares its polyline explicitly and
`check()` fails the build on node overlap, edge-through-node, short clearance
or edge-edge crossing, the same rules the diagram-layout validator uses
(orthogonal only, >=15px clearance, no crossing).
"""
import html
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icons as _icons

FA = "html=1;fontFamily=Vazirmatn;textDirection=rtl;"
FONT = "Vazirmatn"
ICON_COLOR = _icons.DEFAULT_COLOR

# Harmonized pastel set: every fill shares the same lightness, every stroke is its
# saturated pair. Semantic roles only. A shape whose colors are not one of these
# pairs fails the gate (aesthetics.md section 2).
PAL = {
    "user":     ("#fff2cc", "#d6b656"), # emphasis / person / the thing under focus
    "id":       ("#dae8fc", "#6c8ebf"), # service / process
    "auto":     ("#ffe6cc", "#d79b00"), # infra / gateway / external
    "plat":     ("#d5e8d4", "#82b366"), # data / output
    "infra":    ("#f5f5f5", "#999999"), # neutral / annotation / chips
    "manual":   ("#f8cecc", "#b85450"), # danger / human
    "decision": ("#e1d5e7", "#9673a6"), # triage / verdict / gate
    "card":     ("#ffffff", "#cccccc"), # nested surface (rows inside a panel)
}
PALETTE_OK = set(PAL.values())
CLEAR = 15.0


def _esc(s):
    return html.escape(s).replace("&lt;br&gt;", "&lt;br&gt;")


# ---- label metrics: the builder checks that text and icons actually fit -------
LINE_TITLE = 1.25   # line height factors, calibrated against Vazirmatn renders
LINE_ROLE = 1.30
LINE_BADGE = 1.45
CHAR_W = 0.52       # average glyph width in em (Persian and Latin mixed)


def _lines(text, width, fs):
    """Estimated number of wrapped lines for `text` in a shape `width` wide."""
    if not text:
        return 0
    per_line = max(6.0, width / (fs * CHAR_W))
    total = 0
    for part in str(text).split("<br>"):
        total += max(1, math.ceil(len(part) / per_line))
    return total


def _label_height(title, role, badges, width, fs, role_fs=17, badge_fs=15):
    h = _lines(title, width, fs) * fs * LINE_TITLE
    if role:
        h += _lines(role, width, role_fs) * role_fs * LINE_ROLE
    if badges:
        h += badge_fs * LINE_BADGE
    return h


def _fit_width(label, fs, pad=24):
    """Width a chip needs so its label stays on one line."""
    return max(40, int(len(str(label)) * fs * CHAR_W + pad))


def _seg_hits_box(x1, y1, x2, y2, box, pad=0.0):
    """True when an axis-aligned segment enters the (padded) box."""
    bx, by, bw, bh = box
    bx, by, bw, bh = bx - pad, by - pad, bw + 2 * pad, bh + 2 * pad
    lo_x, hi_x = min(x1, x2), max(x1, x2)
    lo_y, hi_y = min(y1, y2), max(y1, y2)
    return not (hi_x <= bx or lo_x >= bx + bw or hi_y <= by or lo_y >= by + bh)


def _trimmed(path, clear):
    """Route segments with `clear` px cut off both ends, so border contact is not a 'near-miss'."""
    segs = []
    n = len(path) - 1
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(path, path[1:])):
        dx, dy = x2 - x1, y2 - y1
        length = (dx * dx + dy * dy) ** 0.5
        if length < 0.01:
            continue
        ux, uy = dx / length, dy / length
        a = clear if i == 0 else 0.0
        b = clear if i == n - 1 else 0.0
        if length <= a + b:
            a, b = length * 0.3, length * 0.3
        segs.append((x1 + ux * a, y1 + uy * a, x2 - ux * b, y2 - uy * b))
    return segs


def _crosses(a, b):
    (ax1, ay1, ax2, ay2), (bx1, by1, bx2, by2) = a, b
    a_h = abs(ay1 - ay2) < 0.01
    b_h = abs(by1 - by2) < 0.01
    if a_h == b_h:
        return False
    if not a_h:
        (ax1, ay1, ax2, ay2), (bx1, by1, bx2, by2) = (bx1, by1, bx2, by2), (ax1, ay1, ax2, ay2)
        a_h = True
    # a horizontal, b vertical
    if not (min(bx1, bx2) < min(ax1, ax2) or max(ax1, ax2) < min(bx1, bx2)):
        return False
    return min(ay1, ay2) <= min(by1, by2) <= max(ay1, ay2) and min(bx1, bx2) <= ax1 <= max(bx1, bx2)


class Diagram:
    def __init__(self, name, width, height, font=FONT, rtl=True):
        self.name, self.w, self.h = name, width, height
        self.font, self.rtl = font, rtl
        self.V, self.E, self.BG, self.LATE = [], [], [], []
        self.boxes, self.panels, self.routes = {}, [], []
        self.flags, self.icons, self.rows, self.pills = {}, [], {}, []
        self.meta, self.parents = {}, {}

    # ---------------- panels (decorative layer backgrounds, NOT containers)
    def panel(self, x, y, w, h, title, subtitle=None):
        # background layer: emitted BEFORE edges so lines are never painted over
        self.BG.append(f'<mxCell id="p{len(self.panels)}" value="" style="rounded=1;whiteSpace=wrap;html=1;'
                      f'fillColor=#fbfbfb;strokeColor=#ced4da;strokeWidth=1;" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.panels.append((x, y, w, h))
        self.text(f"pt{len(self.panels)}", x + 24, y + 8, 400, 24, title, fs=15, color="#868e96", bold=True)
        if subtitle:
            self.text(f"ps{len(self.panels)}", x + 24, y + 8, w - 48, 24, subtitle, fs=14, color="#adb5bd")

    def loop_panel(self, x, y, w, h, title, kind="id"):
        """Modern dashed section boundary with a title pill seated on its top border.

        The pill is the visual signature of a designed diagram: the section title
        reads as part of the boundary, not as floating text inside it.
        """
        f, s = PAL[kind]
        self.BG.append(f'<mxCell id="lp{len(self.panels)}" value="" style="rounded=1;arcSize=6;'
                      f'whiteSpace=wrap;html=1;fillColor=none;strokeColor={s};strokeWidth=2;'
                      f'dashed=1;" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        rect = (x, y, w, h)
        self.panels.append(rect)
        self.pill(f"lp{len(self.panels)}_pill", x + 20, y - 14, title, kind, rect)

    def pill(self, cid, x, y, label, kind="id", on=None, fs=18, h=32):
        """Rounded title pill. With `on=(px,py,pw,ph)` the gate checks it sits on
        that panel's top border (pill center on the border line)."""
        f, s = PAL[kind]
        w = int(len(label) * (fs * 0.56) + 40)
        st = (f"rounded=1;arcSize=14;whiteSpace=wrap;html=1;fontFamily={self.font};fontSize={fs};"
              f"fillColor={f};strokeColor={s};strokeWidth=1.5;fontStyle=1;align=center;verticalAlign=middle;")
        self.V.append(f'<mxCell id="{cid}" value="{_esc(label)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        if on:
            self.pills.append((cid, on, (x, y, w, h)))
        return w

    # ---------------- nodes
    def box(self, cid, x, y, w, h, title, role=None, kind="plat", fs=20,
            rtl=None, dashed=False, badges=None, icon=None, icon_size=34,
            row=None, contained=False, surface=False):
        """A node. Palette gate: `kind` must be a PAL key, colors come from the table only.

        icon: name from icons.py, placed centered above the label (the label moves
        to the bottom of the shape). row: tag shared by same-level shapes, the gate
        then enforces identical y and height. contained: shape lives inside another
        shape (chips), exempt from the overlap gate. surface: background card that
        routes may cross, exempt from the clearance gate.
        """
        rtl = self.rtl if rtl is None else rtl
        if kind not in PAL:
            raise SystemExit(f"palette gate: {cid} kind '{kind}' is not a PAL key {sorted(PAL)}")
        f, s = PAL[kind]
        val = _esc(title)
        if role:
            val += "&lt;br&gt;&lt;font style='font-size:17px;color:#495057'&gt;" + _esc(role) + "&lt;/font&gt;"
        if badges:
            chips = "&amp;nbsp;&amp;nbsp;".join(
                f"&lt;span style='color:{c};font-size:15px'&gt;{_esc(b)}&lt;/span&gt;" for b, c in badges)
            val += "&lt;br&gt;" + chips
        d = "textDirection=rtl;" if rtl else ""
        va = "verticalAlign=bottom;spacingBottom=10;" if icon else "verticalAlign=middle;spacing=4;"
        st = (f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;fontFamily={self.font};{d}fontSize={fs};fillColor={f};"
              f"strokeColor={s};strokeWidth=2;align=center;{va}"
              + "fontStyle=1;" + ("dashed=1;" if dashed else ""))
        self.V.append(f'<mxCell id="{cid}" value="{val}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        text_h = _label_height(title, role, badges, max(40, w - 16), fs)
        icon_block = (14 + icon_size + 6) if icon else 0
        icon_at = None
        need = icon_block + text_h + (10 if icon else 12)
        if icon and need > h + 0.5:
            # The box is too short for icon above label. If the label is narrow
            # enough, park the icon in the left gutter instead of overlapping it.
            widest = max([len(part) for part in [title or ""] + [role or ""] + [b for b, _ in (badges or [])]] or [0])
            text_w = min(w - 16, widest * max(fs, 15) * CHAR_W)
            if (w - text_w) / 2 >= icon_size + 16 and text_h + 12 <= h + 0.5:
                icon_at = (x + 16, y + (h - icon_size) / 2)
                need = text_h + 12
            else:
                raise SystemExit(
                    f"box {cid}: height {h} cannot hold its label "
                    f"(estimated {int(need)}px, icon block {int(icon_block)}px) and "
                    f"there is no side gutter for the icon. Grow the box or shorten the text.")
        self.meta[cid] = {"fs": fs, "text_h": text_h, "icon": icon,
                          "icon_size": icon_size, "title": title, "icon_at": icon_at}
        self.boxes[cid] = (x, y, w, h)
        fl = set()
        if contained:
            fl.add("contained")
        if surface:
            fl.add("surface")
        if fl:
            self.flags[cid] = fl
        if icon:
            ix, iy = icon_at if icon_at else (x + (w - icon_size) / 2, y + 14)
            self.icon(f"{cid}_icon", icon, ix, iy, icon_size)
        if row is not None:
            self.rows.setdefault(row, []).append((cid, y, h))

    def icon(self, cid, name, x, y, size=34, color=ICON_COLOR):
        """Monochrome line icon composed of native shapes. One size per level,
        one color per diagram (icons.md). Never use shape=image data URIs: they
        do not render in headless PNG export (verified on draw.io 31.x)."""
        self.icons.append((cid, size))
        v_cells, e_cells = _icons.cells(name, x, y, size, color, prefix=cid)
        # icon strokes must paint OVER the node's opaque fill, so they go to the
        # late bucket (after vertices). Painting them with the edges hides them.
        self.LATE.extend(e_cells)
        self.V.extend(v_cells)

    def chip(self, cid, x, y, w, h, label, fs=16, contained=True, parent=None):
        """Small neutral pill for micro-pipeline steps and in-box capability lists.

        `parent`: the box that visually owns this chip. The gate then checks that
        the chip stays inside it with an 8px margin and that its label fits on one
        line. `stack_chips` uses this to place a whole capability list automatically.
        """
        st = (f"rounded=1;arcSize=4;whiteSpace=wrap;html=1;fontFamily={self.font};fontSize={fs};"
              f"fillColor=#f5f5f5;strokeColor=#999999;strokeWidth=1;align=center;verticalAlign=middle;")
        self.V.append(f'<mxCell id="{cid}" value="{_esc(label)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        if contained:
            self.flags[cid] = {"contained"}
        if parent:
            self.parents[cid] = parent
        if _lines(label, max(10, w - 12), fs) > 1:
            raise SystemExit(
                f"chip {cid}: label '{label}' does not fit {w}px at {fs}px. "
                f"Use _fit_width(label, fs) or shorten the label.")
        return w

    def stack_chips(self, parent, x, y, w, avail_h, labels, fs=16, gap=6,
                    min_h=24, prefix="cap"):
        """Fill a region of `parent` with a vertical stack of capability chips.

        The chip height is derived from the space actually available, so the last
        chip can never sit on the container border. Returns the chip ids.
        """
        n = len(labels)
        h = (avail_h - gap * (n - 1)) / n if n else 0
        if h < min_h:
            raise SystemExit(
                f"stack_chips({parent}): {n} chips need {min_h}px each, "
                f"only {int(avail_h)}px available. Grow the container or cut a chip.")
        h = int(h)
        ids = []
        for i, label in enumerate(labels):
            cid = f"{prefix}{i}"
            self.chip(cid, x, y + i * (h + gap), w, h, label, fs=fs, parent=parent)
            ids.append(cid)
        return ids

    def row_card(self, cid, x, y, w, h, surface=True):
        """Nested white card used as a row surface inside a plugin/extension table."""
        st = (f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#cccccc;"
              f"strokeWidth=1.5;")
        self.V.append(f'<mxCell id="{cid}" value="" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        if surface:
            self.flags[cid] = {"surface"}

    def text(self, cid, x, y, w, h, val, fs=16, color="#495057", bold=False, align="left", rtl=None):
        rtl = self.rtl if rtl is None else rtl
        d = "textDirection=rtl;" if rtl else ""
        st = (f"text;html=1;fontFamily={self.font};{d}fontSize={fs};fontColor={color};align={align};"
              f"verticalAlign=middle;whiteSpace=wrap;" + ("fontStyle=1;" if bold else ""))
        self.V.append(f'<mxCell id="{cid}" value="{_esc(val)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def note(self, cid, x, y, w, h, val, fs=16):
        st = (f"rounded=0;whiteSpace=wrap;html=1;fontFamily={self.font};fontSize={fs};"
              "fillColor=#fffbe6;strokeColor=#d6b656;align=left;verticalAlign=middle;spacing=6;dashed=1;")
        self.V.append(f'<mxCell id="{cid}" value="{_esc(val).replace(chr(10), "&lt;br&gt;")}" style="{st}" '
                      f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)   # notes are shapes too: they must not collide

    # ---------------- edges: the route is declared, never guessed
    def edge(self, cid, src, tgt, path, label="", dashed=False, color="#2b2b2b", width=2,
             double=False, clear=None, arrow_size=8, label_bold=True, late=False):
        """path: [(x,y), ...] absolute, first point on src border, last on tgt border.

        Canonical look: 2px dark line, rounded bends, small solid triangle arrowhead,
        bold label with a white label background. double=True for bidirectional links.
        clear: per-route clearance override (2-4 for micro edges between chips).
        late=True for edges that live INSIDE a filled surface (chip pipelines):
        they must paint after vertices or the surface fill hides them.
        """
        assert len(path) >= 2, cid
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            assert abs(x1 - x2) < 0.01 or abs(y1 - y2) < 0.01, f"{cid}: diagonal segment"
        self.routes.append((cid, path, clear))
        d = "textDirection=rtl;" if self.rtl else ""
        st = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;jettySize=auto;html=1;fontFamily={self.font};"
              f"{d}fontSize=16;fontStyle={1 if label_bold else 0};"
              f"endArrow=block;endFill=1;endSize={arrow_size};strokeWidth={width};"
              f"strokeColor={color};labelBackgroundColor=#ffffff;"
              + (f"startArrow=block;startFill=1;startSize={arrow_size};" if double else "")
              + ("dashed=1;" if dashed else ""))
        sx, sy = path[0]
        tx, ty = path[-1]
        st += f"exitX={self._anchor(src, sx, sy)[0]};exitY={self._anchor(src, sx, sy)[1]};exitDx=0;exitDy=0;"
        st += f"entryX={self._anchor(tgt, tx, ty)[0]};entryY={self._anchor(tgt, tx, ty)[1]};entryDx=0;entryDy=0;"
        pts = path[1:-1]
        if pts:
            geom = ('<mxGeometry relative="1" as="geometry"><Array as="points">'
                    + "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts)
                    + "</Array></mxGeometry>")
        else:
            geom = '<mxGeometry relative="1" as="geometry"/>'
        self.E.append(f'<mxCell id="{cid}" value="{_esc(label)}" style="{st}" edge="1" parent="1" '
                      f'source="{src}" target="{tgt}">{geom}</mxCell>')
        if late:
            self.LATE.append(self.E.pop())

    def _anchor(self, nid, px, py):
        x, y, w, h = self.boxes[nid]
        ax = min(max((px - x) / w, 0.0), 1.0)
        ay = min(max((py - y) / h, 0.0), 1.0)
        if abs(px - x) < 0.51 and y < py < y + h:
            ax, ay = 0.0, (py - y) / h
        elif abs(px - (x + w)) < 0.51 and y < py < y + h:
            ax, ay = 1.0, (py - y) / h
        elif abs(py - y) < 0.51 and x < px < x + w:
            ax, ay = (px - x) / w, 0.0
        elif abs(py - (y + h)) < 0.51 and x < px < x + w:
            ax, ay = (px - x) / w, 1.0
        return round(ax, 3), round(ay, 3)

    # ---------------- geometry + aesthetics gate
    def check(self, strict_clear=CLEAR):
        problems = []
        ids = list(self.boxes)
        for a, b in itertools.combinations(ids, 2):
            ax, ay, aw, ah = self.boxes[a]
            bx, by, bw, bh = self.boxes[b]
            fa, fb = self.flags.get(a, set()), self.flags.get(b, set())
            contains = ((ax <= bx and ay <= by and ax + aw >= bx + bw and ay + ah >= by + bh)
                        or (bx <= ax and by <= ay and bx + bw >= ax + aw and by + ah >= ay + ah))
            if "contained" in fa or "contained" in fb or contains:
                continue
            if ax < bx + bw + 10 and bx < ax + aw + 10 and ay < by + bh + 10 and by < ay + ah + 10:
                problems.append(f"node overlap: {a} / {b}")
        for cid, meta in self.meta.items():
            x, y, w, h = self.boxes[cid]
            if meta["icon"] and not meta.get("icon_at"):
                icon_bottom = y + 14 + meta["icon_size"]
                text_top = y + h - 10 - meta["text_h"]
                if text_top < icon_bottom + 2:
                    problems.append(
                        f"icon overlaps label in {cid}: label starts at {int(text_top)}px, "
                        f"icon ends at {int(icon_bottom)}px")
            elif meta["text_h"] + 12 > h + 0.5:
                problems.append(f"label overflows {cid}: needs {int(meta['text_h'] + 12)}px in {h}px")
        for cid, parent in self.parents.items():
            if parent not in self.boxes:
                continue
            cx, cy, cw, ch = self.boxes[cid]
            px, py, pw, ph = self.boxes[parent]
            if not (px + 6 <= cx and cx + cw <= px + pw - 6
                    and py + 6 <= cy and cy + ch <= py + ph - 6):
                problems.append(f"chip {cid} escapes its container {parent}")
        for cid, path, clear in self.routes:
            clr = strict_clear if clear is None else clear
            for cid2, path2, _ in self.routes:
                if cid >= cid2:
                    continue
                for s1 in zip(path, path[1:]):
                    for s2 in zip(path2, path2[1:]):
                        if _crosses((*s1[0], *s1[1]), (*s2[0], *s2[1])):
                            problems.append(f"edge crossing: {cid} x {cid2}")
            for nid, box in self.boxes.items():
                if "surface" in self.flags.get(nid, set()):
                    continue
                for s in _trimmed(path, clr):
                    if _seg_hits_box(s[0], s[1], s[2], s[3], box, clr):
                        problems.append(f"edge {cid} passes within {int(clr)}px of node {nid}")
                        break
            # every route point must stay on the page
            for x, y in path:
                if not (0 <= x <= self.w and 0 <= y <= self.h):
                    problems.append(f"edge {cid} leaves the canvas at ({x},{y})")
        # aesthetic gates: the diagram must read as designed, not just open
        sizes = sorted({s for _, s in self.icons})
        if len(sizes) > 2:
            problems.append(f"icon sizes not uniform (max 2 sizes per diagram): {sizes}")
        if any(s < 16 or s > 40 for s in sizes):
            problems.append(f"icon size out of range 16-40px: {sizes}")
        for row, items in sorted(self.rows.items()):
            ys = {(y, h) for _, y, h in items}
            if len(ys) > 1:
                problems.append(f"row '{row}' shapes not uniform in y/height: {sorted(ys)}")
        for cid, (px, py, pw, ph), (fx, fy, fw, fh) in self.pills:
            if abs((fy + fh / 2) - py) > 3:
                problems.append(f"title pill {cid} not seated on panel top border")
            if not (px - 1 <= fx and fx + fw <= px + pw + 1):
                problems.append(f"title pill {cid} outside panel x-range")
        if problems:
            raise SystemExit("geometry check failed:\n  " + "\n  ".join(sorted(set(problems))))
        return (f"geometry ok: {len(self.boxes)} nodes, {len(self.routes)} edges, "
                f"0 overlaps, 0 crossings, palette and icon gates clean")

    # ---------------- output
    def save(self, path):
        xml = ('<mxfile host="app.diagrams.net" type="device">'
               f'<diagram name="{self.name}" id="{self.name}">'
               f'<mxGraphModel dx="{self.w}" dy="{self.h}" grid="1" gridSize="10" guides="1" page="1" '
               f'pageWidth="{self.w}" pageHeight="{self.h}" math="0" shadow="0"><root>'
               '<mxCell id="0"/><mxCell id="1" parent="0"/>'
               + "".join(self.BG) + "".join(self.E) + "".join(self.V) + "".join(self.LATE) +
               '</root></mxGraphModel></diagram></mxfile>')
        open(path, "w").write(xml)
        return path
