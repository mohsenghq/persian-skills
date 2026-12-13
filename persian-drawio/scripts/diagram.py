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
CLASSIC = {
    "palette": {
        "user":     ("#fff2cc", "#d6b656"),
        "id":       ("#dae8fc", "#6c8ebf"),
        "auto":     ("#ffe6cc", "#d79b00"),
        "plat":     ("#d5e8d4", "#82b366"),
        "infra":    ("#f5f5f5", "#999999"),
        "manual":   ("#f8cecc", "#b85450"),
        "decision": ("#e1d5e7", "#9673a6"),
        "card":     ("#ffffff", "#cccccc"),
    },
    "canvas": None,
    "surface": "#ffffff",
    "surfaceAlt": "#fbfbfb",
    "border": "#ced4da",
    "borderStrong": "#adb5bd",
    "ink": "#000000",
    "muted": "#495057",
    "subtle": "#868e96",
    "accent": "#1f3a5f",
    "accentSoft": "#f5f5f5",
    "icon": "#1f3a5f",
    "mono": "JetBrains Mono",
}
THEMES = {"classic": CLASSIC}
PAL = CLASSIC["palette"]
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
    # a is horizontal, b is vertical: b's x is inside a, a's y is inside b
    return (min(bx1, bx2) <= ax1 <= max(bx1, bx2)
            and min(ay1, ay2) <= by1 <= max(ay1, ay2))


class Diagram:
    def __init__(self, name, width, height, font=FONT, rtl=True):
        self.name, self.w, self.h = name, width, height
        self.font, self.rtl = font, rtl
        self.theme = "classic"
        self.tokens = CLASSIC
        self.pal = PAL
        self.icon_color = self.tokens["icon"]
        self.V, self.E, self.BG, self.LATE = [], [], [], []
        self.boxes, self.panels, self.routes = {}, [], []
        self.flags, self.icons, self.rows, self.pills = {}, [], {}, []
        self.meta, self.parents, self.cards = {}, {}, {}
        if self.tokens.get("canvas"):
            self.BG.append(
                f'<mxCell id="pagebg" value="" style="rounded=0;whiteSpace=wrap;html=1;'
                f'fillColor={self.tokens["canvas"]};strokeColor=none;" vertex="1" parent="1">'
                f'<mxGeometry x="0" y="0" width="{self.w}" height="{self.h}" as="geometry"/></mxCell>')

    # ---------------- panels (decorative layer backgrounds, NOT containers)
    def _pair(self, kind):
        entry = self.pal[kind]
        return entry[0], entry[1]

    def _inks(self, kind):
        entry = self.pal[kind]
        if len(entry) == 2:
            return self.tokens["ink"], self.tokens["muted"]
        return entry[2], entry[3]

    def panel(self, x, y, w, h, title, subtitle=None):
        # background layer: emitted BEFORE edges so lines are never painted over
        self.BG.append(f'<mxCell id="p{len(self.panels)}" value="" style="rounded=1;whiteSpace=wrap;html=1;'
                      f'fillColor={self.tokens["surfaceAlt"]};strokeColor={self.tokens["border"]};'
                      f'strokeWidth=1;" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.panels.append((x, y, w, h))
        self.text(f"pt{len(self.panels)}", x + 24, y + 8, 400, 24, title, fs=15,
                  color=self.tokens["subtle"], bold=True)
        if subtitle:
            self.text(f"ps{len(self.panels)}", x + 24, y + 8, w - 48, 24, subtitle, fs=14,
                      color=self.tokens["subtle"])

    def loop_panel(self, x, y, w, h, title, kind="id"):
        """Modern dashed section boundary with a title pill seated on its top border.

        The pill is the visual signature of a designed diagram: the section title
        reads as part of the boundary, not as floating text inside it.
        """
        f, s = self._pair(kind)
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
        f, s = self._pair(kind)
        ink, _ = self._inks(kind)
        w = int(len(label) * (fs * 0.56) + 40)
        st = (f"rounded=1;arcSize=14;whiteSpace=wrap;html=1;fontFamily={self.font};fontSize={fs};"
              f"{'textDirection=rtl;' if self.rtl else ''}"
              f"fillColor={f};strokeColor={s};strokeWidth=1.5;fontColor={ink};"
              f"fontStyle=1;align=center;verticalAlign=middle;")
        self.V.append(f'<mxCell id="{cid}" value="{_esc(label)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        if on:
            self.pills.append((cid, on, (x, y, w, h)))
        return w

    # ---------------- nodes
    def box(self, cid, x, y, w, h, title, role=None, kind="plat", fs=20,
            rtl=None, dashed=False, badges=None, icon=None, icon_size=34,
            row=None, contained=False, surface=False, fg=None, role_color=None,
            align="center", stroke=2, role_fs=17):
        """A node. Palette gate: `kind` must be a palette key, colors come from the table only.

        icon: name from icons.py, placed centered above the label (the label moves
        to the bottom of the shape). row: tag shared by same-level shapes, the gate
        then enforces identical y and height. contained: shape lives inside another
        shape (chips), exempt from the overlap gate. surface: background card that
        routes may cross, exempt from the clearance gate. fg/role_color override the
        text inks when a semantic role is not enough (dark terminal cards).
        """
        rtl = self.rtl if rtl is None else rtl
        if kind not in self.pal:
            raise SystemExit(f"palette gate: {cid} kind '{kind}' is not a palette key {sorted(self.pal)}")
        f, s = self._pair(kind)
        ink, sub = self._inks(kind)
        fg = fg or ink
        role_color = role_color or sub
        val = _esc(title)
        if role:
            val += f"&lt;br&gt;&lt;font style='font-size:{role_fs}px;color:{role_color}'&gt;" + _esc(role) + "&lt;/font&gt;"
        if badges:
            chips = "&amp;nbsp;&amp;nbsp;".join(
                f"&lt;span style='color:{c or sub};font-size:15px'&gt;{_esc(b)}&lt;/span&gt;" for b, c in badges)
            val += "&lt;br&gt;" + chips
        d = "textDirection=rtl;" if rtl else ""
        va = "verticalAlign=bottom;spacingBottom=10;" if icon else "verticalAlign=middle;spacing=4;"
        st = (f"rounded=1;arcSize=8;whiteSpace=wrap;html=1;fontFamily={self.font};{d}fontSize={fs};fillColor={f};"
              f"strokeColor={s};strokeWidth={stroke};align={align};fontColor={fg};{va}"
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

    def icon(self, cid, name, x, y, size=34, color=None):
        """Monochrome line icon composed of native shapes. One size per level,
        one color per diagram (icons.md). Never use shape=image data URIs: they
        do not render in headless PNG export (verified on draw.io 31.x)."""
        color = color or self.icon_color
        self.icons.append((cid, size, color))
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
        st = (f"rounded=1;arcSize=4;whiteSpace=wrap;html=1;fontFamily={self.font};"
              f"{'textDirection=rtl;' if self.rtl else ''}fontSize={fs};"
              f"fillColor={self.tokens['surfaceAlt']};strokeColor={self.tokens['border']};"
              f"strokeWidth=1;fontColor={self.tokens['ink']};align=center;verticalAlign=middle;")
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
        st = (f"rounded=1;arcSize=6;whiteSpace=wrap;html=1;fillColor={self.tokens['surface']};"
              f"strokeColor={self.tokens['border']};strokeWidth=1.5;")
        self.V.append(f'<mxCell id="{cid}" value="" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        if surface:
            self.flags[cid] = {"surface"}

    def text(self, cid, x, y, w, h, val, fs=16, color=None, bold=False, align="left", rtl=None,
             font=None, line_height=None):
        rtl = self.rtl if rtl is None else rtl
        color = color or self.tokens["muted"]
        d = "textDirection=rtl;" if rtl else ""
        font = font or self.font
        st = (f"text;html=1;fontFamily={font};{d}fontSize={fs};fontColor={color};align={align};"
              f"verticalAlign=middle;whiteSpace=wrap;" + ("fontStyle=1;" if bold else ""))
        self.V.append(f'<mxCell id="{cid}" value="{_esc(val)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def note(self, cid, x, y, w, h, val, fs=16):
        st = (f"rounded=0;whiteSpace=wrap;html=1;fontFamily={self.font};"
              f"{'textDirection=rtl;' if self.rtl else ''}fontSize={fs};"
              "fillColor=#fffbe6;strokeColor=#d6b656;align=left;verticalAlign=middle;spacing=6;dashed=1;")
        self.V.append(f'<mxCell id="{cid}" value="{_esc(val).replace(chr(10), "&lt;br&gt;")}" style="{st}" '
                      f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)   # notes are shapes too: they must not collide

    # ---------------- edges: the route is declared, never guessed
    def edge(self, cid, src, tgt, path, label="", dashed=False, color=None, width=2,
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
        color = color or self.tokens["ink"]
        d = "textDirection=rtl;" if self.rtl else ""
        st = (f"edgeStyle=orthogonalEdgeStyle;rounded=1;jettySize=auto;html=1;fontFamily={self.font};"
              f"{d}fontSize=16;fontStyle={1 if label_bold else 0};fontColor={self.tokens['ink']};"
              f"endArrow=block;endFill=1;endSize={arrow_size};strokeWidth={width};"
              f"strokeColor={color};labelBackgroundColor={self.tokens['surface']};"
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

    # ---------------- modern UI kit: tokens, surfaces, product patterns
    def _bg_rect(self, cid, x, y, w, h, fill, stroke="none", sw=0, radius=0):
        arc = f"arcSize={max(4, min(50, round(radius * 100 / max(1, min(w, h)))))};" if radius else ""
        self.BG.append(
            f'<mxCell id="{cid}" value="" style="rounded={1 if radius else 0};{arc}whiteSpace=wrap;'
            f'html=1;fillColor={fill};strokeColor={stroke};strokeWidth={sw};" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def _bg_line(self, cid, x1, y1, x2, y2, color=None, width=1, dashed=False):
        color = color or self.tokens["border"]
        self.BG.append(
            f'<mxCell id="{cid}" style="endArrow=none;html=1;rounded=0;strokeWidth={width};'
            f'strokeColor={color};' + ("dashed=1;" if dashed else "") + '" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/>'
            f'<mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')

    def _late_line(self, cid, x1, y1, x2, y2, color=None, width=1, dashed=False):
        color = color or self.tokens["border"]
        self.LATE.append(
            f'<mxCell id="{cid}" style="endArrow=none;html=1;rounded=0;strokeWidth={width};'
            f'strokeColor={color};' + ("dashed=1;" if dashed else "") + '" edge="1" parent="1">'
            f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/>'
            f'<mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')

    def _late_polyline(self, cid, pts, color=None, width=2):
        color = color or self.tokens["accent"]
        assert len(pts) >= 2
        (sx, sy), (tx, ty) = pts[0], pts[-1]
        mid = "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in pts[1:-1])
        self.LATE.append(
            f'<mxCell id="{cid}" style="endArrow=none;html=1;rounded=0;strokeWidth={width};'
            f'strokeColor={color};" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
            f'<mxPoint x="{sx}" y="{sy}" as="sourcePoint"/><mxPoint x="{tx}" y="{ty}" as="targetPoint"/>'
            f'<Array as="points">{mid}</Array></mxGeometry></mxCell>')

    def _late_rect(self, cid, x, y, w, h, fill, radius=0):
        arc = f"arcSize={max(4, min(50, round(radius * 100 / max(1, min(w, h)))))};" if radius else ""
        self.LATE.append(
            f'<mxCell id="{cid}" value="" style="rounded={1 if radius else 0};{arc}whiteSpace=wrap;'
            f'html=1;fillColor={fill};strokeColor=none;" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def blob(self, x, y, w, h, color="#eef2ff", opacity=55):
        """Soft background wash. Decorative only, never a node."""
        self.BG.append(
            f'<mxCell id="blob{len(self.BG)}" value="" style="ellipse;whiteSpace=wrap;html=1;'
            f'fillColor={color};strokeColor=none;opacity={opacity};" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def divider(self, x, y, w, color=None):
        self._bg_line(f"div{len(self.V)}", x, y, x + w, y, color or self.tokens["border"], 1)

    def section_header(self, x, y, w, eyebrow, title, subtitle=None, meta=None,
                       title_fs=36, eyebrow_color=None):
        """Editorial header: eyebrow, display title, muted subtitle, meta chips."""
        ink = self.tokens["ink"]
        self.text(f"hdr_e_{len(self.V)}", x, y, w, 22, eyebrow, fs=14,
                  color=eyebrow_color or self.tokens["accent"], bold=True)
        self.text(f"hdr_t_{len(self.V)}", x, y + 24, w, int(title_fs * 1.2), title,
                  fs=title_fs, color=ink, bold=True)
        if subtitle:
            self.text(f"hdr_s_{len(self.V)}", x, y + 30 + int(title_fs * 1.2), w, 26,
                      subtitle, fs=16, color=self.tokens["muted"])
        if meta:
            gap, fs, h = 8, 14, 28
            widths = [max(64, int(len(m) * fs * 0.52 + 26)) for m in meta]
            total = sum(widths) + gap * (len(meta) - 1)
            bx = x + w - total if not self.rtl else x
            for i, (m, bw) in enumerate(zip(meta, widths)):
                self.badge(f"hdr_m_{i}_{len(self.V)}", bx, y + 6, m, kind="muted", w=bw, h=h)
                bx += bw + gap

    def badge(self, cid, x, y, label, kind="accent", w=None, h=26, fs=14, icon=None):
        f, s = self._pair(kind)
        ink, _ = self._inks(kind)
        if w is None:
            w = max(52, int(len(label) * fs * 0.52 + 24))
        ascii_only = all(ord(ch) < 128 for ch in str(label))
        d = "textDirection=rtl;" if self.rtl and not ascii_only else ""
        st = (f"rounded=1;arcSize=50;whiteSpace=wrap;html=1;fontFamily={self.font};"
              f"{d}fontSize={fs};fontColor={ink};"
              f"fillColor={f};strokeColor={s};strokeWidth=1;align=center;verticalAlign=middle;"
              "fontStyle=1;")
        self.V.append(f'<mxCell id="{cid}" value="{_esc(label)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return w

    def avatar(self, cid, x, y, size, initials, kind="accentSolid"):
        f, s = self._pair(kind)
        self.V.append(
            f'<mxCell id="{cid}" value="" style="ellipse;whiteSpace=wrap;html=1;fillColor={f};'
            f'strokeColor={s};strokeWidth=1;" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{size}" height="{size}" as="geometry"/></mxCell>')
        self.text(f"{cid}_t", x, y, size, size, initials, fs=14, color="#ffffff",
                  bold=True, align="center", rtl=False)

    def button(self, cid, x, y, w, h, label, kind="accentSolid", outline=False, icon=None):
        if outline:
            fill, stroke, ink = self.tokens["surface"], self.tokens["borderStrong"], self.tokens["ink"]
        else:
            fill, stroke = self._pair(kind)
            ink = "#ffffff"
        st = (f"rounded=1;arcSize=14;whiteSpace=wrap;html=1;fontFamily={self.font};"
              f"{'textDirection=rtl;' if self.rtl else ''}fontSize=14;fontColor={ink};"
              f"fillColor={fill};strokeColor={stroke};strokeWidth=1.2;align=center;verticalAlign=middle;"
              "fontStyle=1;")
        self.V.append(f'<mxCell id="{cid}" value="{_esc(label)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        self.flags[cid] = {"contained"}
        if icon:
            self.icon(f"{cid}_ic", icon, x + 12, y + (h - 16) / 2, 16, color=ink)

    def input(self, cid, x, y, w, h, placeholder, icon="search"):
        st = (f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fontFamily={self.font};"
              f"{'textDirection=rtl;' if self.rtl else ''}fontSize=14;fontColor={self.tokens['subtle']};"
              f"fillColor={self.tokens['surface']};strokeColor={self.tokens['border']};strokeWidth=1.2;"
              "align=left;verticalAlign=middle;"
              + ("spacingRight=60;" if self.rtl else "spacingLeft=38;"))
        self.V.append(f'<mxCell id="{cid}" value="{_esc(placeholder)}" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        self.flags[cid] = {"contained"}
        if icon:
            ix = x + w - 44 if self.rtl else x + 12
            self.icon(f"{cid}_ic", icon, ix, y + (h - 16) / 2, 16, color=self.tokens["muted"])

    def browser_frame(self, x, y, w, h, url="app.example.com", chrome=True):
        """A browser window as background chrome. Returns the content rectangle."""
        self._bg_rect("bw_body", x, y, w, h, self.tokens["surface"], self.tokens["border"], 1.5, 16)
        if chrome:
            self._bg_rect("bw_bar", x + 1, y + 1, w - 2, 44, self.tokens["surfaceAlt"], "none", 0, 10)
            self._bg_rect("bw_cover", x + 1, y + 30, w - 2, 20, self.tokens["surfaceAlt"], "none")
            for i, c in enumerate(("#be123c", "#b45309", "#047857")):
                self.V.append(
                    f'<mxCell id="bw_d{i}" value="" style="ellipse;html=1;fillColor={c};strokeColor={c};" '
                    f'vertex="1" parent="1"><mxGeometry x="{x + 18 + i * 15}" y="{y + 18}" width="8" '
                    f'height="8" as="geometry"/></mxCell>')
            uw = min(360, int(w * 0.42))
            self._bg_rect("bw_url", x + (w - uw) / 2, y + 10, uw, 24, self.tokens["surface"],
                          self.tokens["border"], 1, 12)
            self.text("bw_url_t", x + (w - uw) / 2, y + 10, uw, 24, url, fs=14,
                      color=self.tokens["muted"], align="center", rtl=False)
            self._bg_line("bw_sep", x + 1, y + 45, x + w - 1, y + 45, self.tokens["border"], 1)
        return (x + 16, y + 60, w - 32, h - 76)

    def phone_frame(self, x, y, w, h):
        """A phone as background chrome. Returns the screen content rectangle."""
        self._bg_rect("ph_body", x, y, w, h, "#0f172a", "#0f172a", 1, 36)
        self._bg_rect("ph_screen", x + 8, y + 8, w - 16, h - 16, self.tokens["surface"], "none", 0, 28)
        self._bg_rect("ph_island", x + w / 2 - 28, y + 18, 56, 16, "#0f172a", "none", 0, 8)
        self.text("ph_time", x + 16, y + 20, 46, 18, "۹:۴۱", fs=14, color=self.tokens["ink"],
                  bold=True, rtl=False)
        self.icon("ph_wifi", "wifi", x + w - 58, y + 22, 16, color=self.tokens["muted"])
        self.icon("ph_batt", "battery", x + w - 38, y + 22, 16, color=self.tokens["muted"])
        self._bg_rect("ph_home", x + w / 2 - 40, y + h - 16, 80, 4, "#0f172a", "none", 0, 2)
        return (x + 16, y + 54, w - 32, h - 82)

    def terminal_card(self, x, y, w, h, title="pnpm dev", lines=None):
        """Dark terminal surface. lines: [(text, color)]."""
        lines = lines or []
        self._bg_rect("tm_body", x, y, w, h, "#0f172a", "#1e293b", 1, 14)
        self._bg_rect("tm_bar", x + 1, y + 1, w - 2, 36, "#1e293b", "none", 0, 10)
        for i, c in enumerate(("#be123c", "#b45309", "#047857")):
            self.V.append(
                f'<mxCell id="tm_d{i}" value="" style="ellipse;html=1;fillColor={c};strokeColor={c};" '
                f'vertex="1" parent="1"><mxGeometry x="{x + 16 + i * 14}" y="{y + 15}" width="7" '
                f'height="7" as="geometry"/></mxCell>')
        self.text("tm_title", x + 62, y + 6, w - 80, 26, title, fs=14, color="#94a3b8",
                  align="center", rtl=False, font=self.tokens["mono"])
        for i, (line, color) in enumerate(lines):
            self.text(f"tm_l{i}", x + 20, y + 48 + i * 24, w - 40, 22, line, fs=14,
                      color=color, align="left", rtl=False, font=self.tokens["mono"])
        if lines:
            self._late_rect("tm_cursor", x + 24, y + 52 + len(lines) * 24, 8, 16,
                            self.tokens["accent"], 1)

    def app_shell(self, x, y, w, h, title="Acme", nav=None, active="داشبورد",
                  sidebar=180, topbar=True):
        """Sidebar + topbar chrome for a product screenshot. Returns content rect."""
        nav = nav or []
        sx = x + w - sidebar if self.rtl else x
        self._bg_rect("sh_side", sx, y, sidebar, h, self.tokens["surfaceAlt"], "none")
        sep_x = sx if self.rtl else sx + sidebar
        self._bg_line("sh_sep", sep_x, y, sep_x, y + h, self.tokens["border"], 1)
        lx = sx + sidebar - 44 if self.rtl else sx + 16
        self._bg_rect("sh_logo", lx, y + 16, 28, 28, self.tokens["accent"], "none", 0, 8)
        self.text("sh_logo_t", lx, y + 16, 28, 28, "N", fs=14, color="#ffffff",
                  bold=True, align="center", rtl=False)
        tx0 = sx + 14 if self.rtl else sx + 52
        tw0 = sidebar - 58 if self.rtl else sidebar - 68
        self.text("sh_name", tx0, y + 16, tw0, 28, title, fs=16,
                  color=self.tokens["ink"], bold=True)
        for i, (label, icon) in enumerate(nav):
            iy = y + 60 + i * 34
            on = label == active
            if on:
                self._bg_rect(f"sh_on{i}", sx + 10, iy, sidebar - 20, 30,
                              self.tokens["accentSoft"], "none", 0, 8)
            ink = self.tokens["accent"] if on else self.tokens["muted"]
            ix = sx + sidebar - 26 if self.rtl else sx + 16
            self.icon(f"sh_i{i}", icon, ix, iy + 7, 16, color=ink)
            tx = sx + 14 if self.rtl else sx + 38
            tw = sidebar - 48
            self.text(f"sh_t{i}", tx, iy, tw, 30, label, fs=14, color=ink, bold=on)
        if topbar:
            inner_r = x + w - sidebar
            self._bg_rect("sh_top", x, y, w - sidebar, 54, self.tokens["surface"], "none")
            self._bg_line("sh_topsep", x, y + 54, inner_r, y + 54, self.tokens["border"], 1)
            sw = min(240, w - sidebar - 160)
            if self.rtl:
                self.input("sh_search", inner_r - 16 - sw, y + 11, sw, 32, "جست‌وجو...")
                self.icon("sh_bell", "bell", x + 54, y + 19, 16, color=self.tokens["muted"])
                self.avatar("sh_av", x + 16, y + 13, 28, "م", kind="accent")
            else:
                self.input("sh_search", x + 16, y + 11, sw, 32, "جست‌وجو...")
                self.icon("sh_bell", "bell", inner_r - 58, y + 19, 16, color=self.tokens["muted"])
                self.avatar("sh_av", inner_r - 36, y + 13, 28, "م", kind="accent")
            return (x + 16, y + 70, w - sidebar - 32, h - 86)
        return (x + 16, y + 16, w - sidebar - 32, h - 32)

    def card(self, cid, x, y, w, h, title, desc="", icon=None, kind="surface",
             accent="accent", items=None, badge=None, badge_kind=None, meta=None,
             pad=18, tile=44, icon_size=28, radius=14, contained=False,
             status=None, title_fs=18, desc_fs=14, item_fs=14, fg=None):
        """The modern product card: surface, icon tile, title, description, rows.

        This is the building block that makes a diagram read like a real product
        screenshot instead of a box-and-arrow draft. The gate checks that the
        title, description and rows fit the card.
        """
        items = items or []
        f, s = self._pair(kind)
        ink, sub = self._inks(kind)
        ink = fg or ink
        arc = max(4, min(24, round(radius * 100 / max(1, min(w, h)))))
        st = (f"rounded=1;arcSize={arc};whiteSpace=wrap;html=1;fillColor={f};strokeColor={s};"
              f"strokeWidth=1.2;")
        self.V.append(f'<mxCell id="{cid}" value="" style="{st}" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        if contained:
            self.flags[cid] = {"contained"}

        if icon:
            tx = x + w - pad - tile if self.rtl else x + pad
            ty = y + pad
            tf, ts = self._pair(accent)
            self.V.append(
                f'<mxCell id="{cid}_tile" value="" style="rounded=1;arcSize=22;whiteSpace=wrap;html=1;'
                f'fillColor={tf};strokeColor=none;" vertex="1" parent="1">'
                f'<mxGeometry x="{tx}" y="{ty}" width="{tile}" height="{tile}" as="geometry"/></mxCell>')
            self.icon(f"{cid}_ic", icon, tx + (tile - icon_size) / 2, ty + (tile - icon_size) / 2,
                      icon_size, color=self.tokens["icon"])
            bx = x + pad if self.rtl else tx + tile + 12
            bw = (tx - 12) - (x + pad) if self.rtl else (x + w - pad) - (tx + tile + 12)
        else:
            bx, bw = x + pad, w - 2 * pad

        tw = max(40, bw)
        th = _lines(title, tw, title_fs) * title_fs * 1.25
        self.text(f"{cid}_t", bx, y + pad, tw, th + 2, title, fs=title_fs, color=ink, bold=True)
        dh = 0
        if desc:
            dh = _lines(desc, tw, desc_fs) * desc_fs * 1.3
            self.text(f"{cid}_d", bx, y + pad + th + 4, tw, dh + 2, desc, fs=desc_fs, color=sub)
        iy = y + pad + th + (4 + dh if desc else 0) + 10
        items_h = 0
        if items:
            items_h = len(items) * 26 + max(0, len(items) - 1) * 4
            for i, item in enumerate(items):
                label, ic = item if isinstance(item, tuple) else (item, None)
                yy = iy + i * 30
                if ic:
                    ix = bx + bw - 16 if self.rtl else bx
                    self.icon(f"{cid}_ri{i}", ic, ix, yy + 5, 16, color=self.tokens["icon"])
                    tx = bx if self.rtl else bx + 24
                    tw2 = bw - 24
                else:
                    tx, tw2 = bx, bw
                self.text(f"{cid}_r{i}", tx, yy, tw2, 26, label, fs=item_fs, color=ink)
        footer_h = 0
        if badge or meta:
            fy = y + h - 52
            self._bg_line(f"{cid}_fl", x + pad, fy, x + w - pad, fy, self.tokens["border"], 1)
            footer_h = 52
        if badge:
            bk = badge_kind or accent
            bw2 = max(52, int(len(badge) * 14 * 0.52 + 24))
            bx2 = x + w - pad - bw2 if self.rtl else x + pad
            self.badge(f"{cid}_b", bx2, y + h - 40, badge, kind=bk, w=bw2)
        if meta:
            mx = x + pad if self.rtl else x + w - pad - 120
            self.text(f"{cid}_m", mx, y + h - 39, 120, 24, meta, fs=14,
                      color=self.tokens["subtle"], align="left" if self.rtl else "right")
        if status:
            label, sk = status
            dot = self._pair(sk)[1]
            self.V.append(
                f'<mxCell id="{cid}_sd" value="" style="ellipse;html=1;fillColor={dot};strokeColor={dot};" '
                f'vertex="1" parent="1"><mxGeometry x="{x + pad}" y="{y + pad + 6}" width="8" '
                f'height="8" as="geometry"/></mxCell>')
            self.text(f"{cid}_st", x + pad + 12, y + pad, 120, 20, label, fs=14,
                      color=sub, align="left")
        self.cards[cid] = {"pad": pad, "title_h": th, "desc_h": dh,
                           "items_h": items_h + footer_h}

    def kpi_card(self, cid, x, y, w, h, label, value, delta=None, kind="surface",
                 accent="accent", spark=None):
        f, s = self._pair(kind)
        ink, sub = self._inks(kind)
        arc = max(4, min(24, round(12 * 100 / max(1, min(w, h)))))
        self.V.append(f'<mxCell id="{cid}" value="" style="rounded=1;arcSize={arc};whiteSpace=wrap;'
                      f'html=1;fillColor={f};strokeColor={s};strokeWidth=1.2;" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        self.flags[cid] = {"contained"}
        lx = x + 82 if self.rtl else x + 14
        self.text(f"{cid}_l", lx, y + 8, w - 96, 20, label, fs=14, color=sub)
        self.text(f"{cid}_v", x + 14, y + 26, w - 28, 38, value, fs=28, color=ink, bold=True,
                  rtl=False, align="right" if self.rtl else "left")
        if delta:
            dk = "success" if not str(delta).startswith("-") else "danger"
            dx = x + 14 if self.rtl else x + w - 76
            self.badge(f"{cid}_d", dx, y + 8, delta, kind=dk, w=62, h=20, fs=14)
        if spark:
            pts = []
            n = len(spark)
            lo, hi = min(spark), max(spark)
            span = (hi - lo) or 1
            for i, v in enumerate(spark):
                px = x + 14 + i * (w - 28) / max(1, n - 1)
                py = y + h - 18 - (v - lo) / span * 16
                pts.append((round(px, 1), round(py, 1)))
            self._late_polyline(f"{cid}_sp", pts, self._inks(accent)[1], 2)

    def bar_chart(self, cid, x, y, w, h, values, labels=None, title=None,
                  accent="accent", contained=True):
        f, s = self._pair("surface")
        ink, sub = self._inks("surface")
        self.V.append(f'<mxCell id="{cid}" value="" style="rounded=1;arcSize=10;whiteSpace=wrap;'
                      f'html=1;fillColor={f};strokeColor={s};strokeWidth=1.2;" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        if contained:
            self.flags[cid] = {"contained"}
        top = y + 14
        if title:
            self.text(f"{cid}_t", x + 14, y + 10, w - 28, 20, title, fs=14, color=ink, bold=True)
            top = y + 34
        chart_h = h - (top - y) - 34
        base = top + chart_h
        n = len(values)
        gap = 8
        bw = max(6, (w - 28 - gap * (n - 1)) / n)
        hi = max(values) or 1
        for i, v in enumerate(values):
            bh = max(4, v / hi * chart_h)
            slot = (n - 1 - i) if self.rtl else i
            bx = x + 14 + slot * (bw + gap)
            fill = self._inks(accent)[1] if i == n - 1 else self._pair(accent)[0]
            self._late_rect(f"{cid}_b{i}", bx, base - bh, bw, bh, fill, 3)
            if labels and i < len(labels):
                self.text(f"{cid}_l{i}", bx - 2, base + 4, bw + 4, 18, labels[i], fs=14,
                          color=sub, align="center", rtl=False)

    def table_card(self, cid, x, y, w, h, rows, title=None, headers=("نام", "وضعیت", "مقدار"),
                   accent="accent", contained=True):
        f, s = self._pair("surface")
        ink, sub = self._inks("surface")
        self.V.append(f'<mxCell id="{cid}" value="" style="rounded=1;arcSize=10;whiteSpace=wrap;'
                      f'html=1;fillColor={f};strokeColor={s};strokeWidth=1.2;" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self.boxes[cid] = (x, y, w, h)
        if contained:
            self.flags[cid] = {"contained"}
        top = y + 10
        if title:
            self.text(f"{cid}_t", x + 14, y + 10, w - 28, 20, title, fs=14, color=ink, bold=True)
            top = y + 34
        cols = (0.48, 0.26, 0.26)
        inner = w - 28
        cw = [inner * c for c in cols]
        cx, edge = [], x + 14
        if self.rtl:
            edge = x + w - 14
            for width in cw:
                cx.append(edge - width)
                edge -= width
        else:
            for width in cw:
                cx.append(edge)
                edge += width
        for i, htxt in enumerate(headers):
            self.text(f"{cid}_h{i}", cx[i], top, cw[i] - 6, 18, htxt, fs=14,
                      color=sub, bold=True)
        row_h = 24
        for r, row in enumerate(rows):
            ry = top + 22 + r * row_h
            self._late_line(f"{cid}_ln{r}", x + 14, ry - 2, x + w - 14, ry - 2,
                            self.tokens["border"], 1)
            for i, val in enumerate(row[:3]):
                if i == 1:
                    k = "success" if str(val) in ("فعال", "Live", "OK", "موفق") else "warning"
                    bw = min(64, cw[i] - 6)
                    bx = cx[i] + cw[i] - bw - 3 if self.rtl else cx[i]
                    self.badge(f"{cid}_s{r}", bx, ry, str(val), kind=k, w=bw, h=20, fs=14)
                else:
                    self.text(f"{cid}_r{r}_{i}", cx[i], ry, cw[i] - 6, 20, str(val),
                              fs=14, color=ink, rtl=False if i == 2 else self.rtl)

    def list_row(self, cid, x, y, w, title, sub=None, icon=None, value=None,
                 divider=True, h=48, icon_size=16, accent=None):
        """One row of a real product list: icon at the logical start, title,
        muted sub-line, optional value at the logical end, hairline divider."""
        ink, sub_ink = self.tokens["ink"], self.tokens["muted"]
        accent = accent or self.tokens["accent"]
        tx, tw = x, w
        if icon:
            ix = x + w - icon_size if self.rtl else x
            self.icon(f"{cid}_ic", icon, ix, y + (h - icon_size) / 2, icon_size,
                      color=self.tokens["muted"])
            tx = x if self.rtl else x + icon_size + 10
            tw = w - icon_size - 10
        vw = 0
        if value:
            vw = max(44, int(len(str(value)) * 14 * 0.56 + 8))
            vx = x if self.rtl else x + w - vw
            self.text(f"{cid}_v", vx, y + (h - 24) / 2, vw, 24, str(value),
                      fs=15, color=ink, bold=True, align="left", rtl=False)
        if self.rtl:
            tx = x + vw + (8 if value else 0)
            tw = w - icon_size - 10 - vw - (8 if value else 0) if icon else w - vw - (8 if value else 0)
        else:
            tw = w - vw - (8 if value else 0) - (icon_size + 10 if icon else 0)
        bw = tw
        self.text(f"{cid}_t", tx, y + (6 if sub else (h - 22) / 2), bw, 22, title,
                  fs=15, color=ink)
        if sub:
            self.text(f"{cid}_s", tx, y + 26, bw, 18, sub, fs=14, color=sub_ink)
        if divider:
            self._bg_line(f"{cid}_ln", x, y + h - 1, x + w, y + h - 1,
                          self.tokens["border"], 1)

    def stepper(self, x, y, w, steps, active=1, kind="accent"):
        n = len(steps)
        sw = w / n
        for i, label in enumerate(steps):
            cx = x + w - (i + 0.5) * sw if self.rtl else x + (i + 0.5) * sw
            fill = self._pair(kind)[1] if i < active else self.tokens["borderStrong"]
            self.V.append(
                f'<mxCell id="st_c{i}" value="" style="ellipse;html=1;fillColor={fill};strokeColor={fill};" '
                f'vertex="1" parent="1"><mxGeometry x="{cx - 14}" y="{y}" width="28" height="28" '
                f'as="geometry"/></mxCell>')
            self.text(f"st_n{i}", cx - 14, y, 28, 28, str(i + 1), fs=14, color="#ffffff",
                      bold=True, align="center", rtl=False)
            if i < n - 1:
                nx = x + w - (i + 1.5) * sw if self.rtl else x + (i + 1.5) * sw
                self._bg_line(f"st_l{i}", min(cx, nx) + 14, y + 14, max(cx, nx) - 14, y + 14,
                              self.tokens["border"], 1)
            self.text(f"st_t{i}", cx - sw / 2 + 4, y + 34, sw - 8, 20, label, fs=14,
                      color=self.tokens["muted"], align="center")

    def legend(self, x, y, w, items, title=None):
        if title:
            self.text(f"lg_t_{len(self.V)}", x, y, w, 20, title, fs=14,
                      color=self.tokens["subtle"], bold=True)
            y += 24
        n = len(items)
        iw = w / n
        for i, (label, kind) in enumerate(items):
            ix = x + w - i * iw - 14 if self.rtl else x + i * iw
            f, s = self._pair(kind)
            self.V.append(
                f'<mxCell id="lg_s{i}" value="" style="rounded=1;arcSize=20;whiteSpace=wrap;html=1;'
                f'fillColor={f};strokeColor={s};strokeWidth=1;" vertex="1" parent="1">'
                f'<mxGeometry x="{ix}" y="{y + 4}" width="14" height="14" as="geometry"/></mxCell>')
            tx = ix - 8 - (iw - 28) if self.rtl else ix + 22
            self.text(f"lg_l{i}", tx, y, iw - 28, 22, label, fs=14, color=self.tokens["muted"])

    def callout(self, cid, x, y, w, h, title, desc="", kind="accent", icon="info"):
        f, s = self._pair(kind)
        ink, sub = self._inks(kind)
        self.V.append(f'<mxCell id="{cid}" value="" style="rounded=1;arcSize=10;whiteSpace=wrap;'
                      f'html=1;fillColor={f};strokeColor={s};strokeWidth=1;" vertex="1" parent="1">'
                      f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        self._late_rect(f"{cid}_bar", x + w - 4 if self.rtl else x, y + 10, 4, h - 20,
                        self._inks(kind)[1], 2)
        self.icon(f"{cid}_ic", icon, x + w - 36 if self.rtl else x + 16, y + (h - 16) / 2, 16,
                  color=self.tokens["icon"])
        tx = x + 16 if self.rtl else x + 38
        tw = w - 56
        self.text(f"{cid}_t", tx, y + 8, tw, 22, title, fs=16, color=ink, bold=True)
        if desc:
            self.text(f"{cid}_d", tx, y + 30, tw, h - 36, desc, fs=14, color=sub)
        self.boxes[cid] = (x, y, w, h)

    def progress(self, cid, x, y, w, label, pct, kind="accent"):
        self.text(f"{cid}_l", x, y, w, 20, label, fs=14, color=self.tokens["muted"])
        self._late_rect(f"{cid}_bg", x, y + 24, w, 8, self.tokens["border"], 4)
        filled = max(8, w * pct / 100)
        self._late_rect(f"{cid}_fg", x + (w - filled if self.rtl else 0), y + 24,
                        filled, 8, self._inks(kind)[1], 4)

    def toggle(self, cid, x, y, on=True):
        track = self._pair("accentSolid")[0] if on else self.tokens["borderStrong"]
        self._late_rect(f"{cid}_tr", x, y, 40, 22, track, 11)
        self._late_rect(f"{cid}_kn", x + 20 if on else x + 2, y + 2, 18, 18, "#ffffff", 9)

    def swatch(self, cid, x, y, color, name, hex_value, size=34):
        self.V.append(
            f'<mxCell id="{cid}" value="" style="rounded=1;arcSize=18;whiteSpace=wrap;html=1;'
            f'fillColor={color};strokeColor={self.tokens["border"]};strokeWidth=1;" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{size}" height="{size}" as="geometry"/></mxCell>')
        self.text(f"{cid}_n", x, y + size + 4, 92, 18, name, fs=14, color=self.tokens["ink"])
        self.text(f"{cid}_h", x, y + size + 22, 92, 16, hex_value, fs=14,
                  color=self.tokens["subtle"], font=self.tokens["mono"], rtl=False)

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
        for cid, (x, y, w, h) in self.boxes.items():
            if x < -0.5 or y < -0.5 or x + w > self.w + 0.5 or y + h > self.h + 0.5:
                problems.append(f"{cid} leaves the page: ({x},{y},{w},{h})")
        for cid, meta in self.cards.items():
            if cid not in self.boxes:
                continue
            x, y, w, h = self.boxes[cid]
            need = meta["pad"] * 2 + meta["title_h"] + meta["desc_h"] + meta["items_h"]
            if need > h + 0.5:
                problems.append(
                    f"card {cid} content overflows: needs {int(need)}px in {int(h)}px "
                    f"(title {int(meta['title_h'])}, desc {int(meta['desc_h'])}, "
                    f"items {int(meta['items_h'])})")
            if w < 160:
                problems.append(f"card {cid} is {int(w)}px wide, minimum is 160px")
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
        sizes = sorted({s for _, s, _ in self.icons})
        colors = sorted({c for _, _, c in self.icons})
        if len(sizes) > 2:
            problems.append(f"icon sizes not uniform (max 2 sizes per diagram): {sizes}")
        if len(colors) > 2:
            problems.append(f"icon colors not uniform (max 2 inks per diagram): {colors}")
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
