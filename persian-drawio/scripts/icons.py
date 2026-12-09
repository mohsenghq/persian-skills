"""Curated monochrome line-icon set for draw.io nodes, built from native shapes.

WHY NOT SVG IMAGES: `shape=image` with a `data:` URI does not render in the
headless PNG export of draw.io 31.x (verified: it exports blank or a broken-image
placeholder). Native primitives (ellipse, line, rect, triangle, trapezoid,
parallelogram, cylinder, cloud, hexagon, rhombus, document) always render, in
every draw.io build and every export format. So each icon is a small composition
of primitives inside a 24x24 coordinate box, scaled to `size`.

One style everywhere: stroke-based (fill=none), uniform stroke weight, round
visual weight. This uniformity is what makes a diagram read as "designed"
instead of "clip-art" (see icons.md). Never mix styles, never mix sizes on the
same level, never recolor one icon differently from the rest.

Usage (from diagram.py or directly):

    from diagram import Diagram
    d = Diagram("x", 800, 600)
    d.icon("ic1", "db", 40, 40, 30)          # renders as vector primitives

Primitives (coords in a 24x24 box):
    ("ellipse", cx, cy, rx, ry)     stroke-only ellipse
    ("dot", cx, cy, r)          filled dot
    ("line", x1, y1, x2, y2)     straight segment, no arrowhead
    ("rect", x, y, w, h, rx)     rounded rectangle, stroke only
    ("tri", x, y, w, h, dir)    triangle, dir north/south/east/west
    ("trap", x, y, w, h, dir)    trapezoid, dir "up" (narrow top) or "down"
    ("para", x, y, w, h)         parallelogram
    ("cyl", x, y, w, h)         database cylinder
    ("cloud", x, y, w, h)         cloud
    ("hex", x, y, w, h)         hexagon
    ("rhomb", x, y, w, h)         rhombus
    ("doc", x, y, w, h)         document with a wavy bottom
    ("cube", x, y, w, h)         isometric cube (use sparingly, it is 3D)
"""
DEFAULT_COLOR = "#1f3a5f"
MODERN_INK = "#4f46e5"

ICONS = {
    # ---------------------------------------------------------- original set
    "db": [("cyl", 3, 4, 18, 16)],
    "search": [("ellipse", 10.5, 10.5, 6.5, 6.5), ("line", 15.4, 15.4, 21, 21)],
    "filter": [("trap", 3, 3, 18, 12, "down"), ("line", 12, 15, 12, 21)],
    "file": [("rect", 5, 2, 14, 20, 1), ("line", 13, 2, 13, 8), ("line", 13, 8, 19, 8),
             ("line", 9, 12, 15, 12), ("line", 9, 16, 15, 16)],
    "gear": [("ellipse", 12, 12, 3.5, 3.5), ("ellipse", 12, 12, 7, 7),
             ("line", 12, 2.5, 12, 5), ("line", 12, 19, 12, 21.5),
             ("line", 2.5, 12, 5, 12), ("line", 19, 12, 21.5, 12),
             ("line", 5.3, 5.3, 7.05, 7.05), ("line", 16.95, 16.95, 18.7, 18.7),
             ("line", 5.3, 18.7, 7.05, 16.95), ("line", 16.95, 7.05, 18.7, 5.3)],
    "scale": [("line", 12, 4, 12, 20), ("line", 3, 7, 21, 7), ("line", 8, 20, 16, 20),
              ("line", 5, 7, 5, 11), ("line", 19, 7, 19, 11),
              ("line", 2, 11, 8, 11), ("line", 16, 11, 22, 11)],
    "user": [("ellipse", 12, 7.5, 4, 4), ("trap", 5, 13, 14, 8, "up")],
    "shield": [("line", 12, 2, 20, 5), ("line", 20, 5, 20, 12), ("line", 20, 12, 12, 21),
               ("line", 12, 21, 4, 12), ("line", 4, 12, 4, 5), ("line", 4, 5, 12, 2)],
    "bug": [("ellipse", 12, 13.5, 5, 5), ("line", 12, 8.5, 12, 5),
            ("line", 9, 6, 11, 8), ("line", 15, 6, 13, 8),
            ("line", 7, 12, 3.5, 10.5), ("line", 7, 15, 3.5, 16.5),
            ("line", 17, 12, 20.5, 10.5), ("line", 17, 15, 20.5, 16.5)],
    "target": [("ellipse", 12, 12, 8, 8), ("ellipse", 12, 12, 4, 4), ("dot", 12, 12, 1.2)],
    "globe": [("ellipse", 12, 12, 8, 8), ("ellipse", 12, 12, 3.2, 8), ("line", 4, 12, 20, 12)],
    "eye": [("ellipse", 12, 12, 9, 5.5), ("ellipse", 12, 12, 2.5, 2.5)],
    "network": [("ellipse", 12, 4.5, 2.5, 2.5), ("ellipse", 5, 19, 2.5, 2.5),
                ("ellipse", 19, 19, 2.5, 2.5), ("dot", 12, 12, 1.5),
                ("line", 12, 7, 12, 11), ("line", 10.8, 13, 6.4, 17),
                ("line", 13.2, 13, 17.6, 17)],
    "clock": [("ellipse", 12, 12, 8, 8), ("line", 12, 7, 12, 12), ("line", 12, 12, 15.5, 14)],
    "alert": [("tri", 3, 3, 18, 18, "north"), ("line", 12, 9.5, 12, 14), ("dot", 12, 17, 0.9)],
    "check": [("ellipse", 12, 12, 8, 8), ("line", 8.5, 12, 11, 14.5), ("line", 11, 14.5, 15.5, 9.5)],
    "xcircle": [("ellipse", 12, 12, 8, 8), ("line", 9, 9, 15, 15), ("line", 15, 9, 9, 15)],
    "key": [("ellipse", 7, 12, 4, 4), ("line", 11, 12, 21, 12),
            ("line", 18, 12, 18, 15.5), ("line", 21, 12, 21, 15.5)],
    "cloud": [("cloud", 3, 6, 18, 12)],
    "terminal": [("rect", 3, 4, 18, 16, 2), ("line", 7.5, 10, 10.5, 12),
                 ("line", 10.5, 12, 7.5, 14), ("line", 12.5, 14, 17, 14)],
    "chart": [("line", 3, 20, 21, 20), ("rect", 6, 12, 3, 8, 0),
              ("rect", 11, 8, 3, 12, 0), ("rect", 16, 14, 3, 6, 0)],
    "layers": [("para", 3, 4, 18, 6), ("para", 3, 10, 18, 6), ("para", 3, 16, 18, 6)],
    "cpu": [("rect", 6, 6, 12, 12, 1), ("rect", 10, 10, 4, 4, 0),
            ("line", 9, 2, 9, 6), ("line", 15, 2, 15, 6),
            ("line", 9, 18, 9, 22), ("line", 15, 18, 15, 22),
            ("line", 2, 9, 6, 9), ("line", 2, 15, 6, 15),
            ("line", 18, 9, 22, 9), ("line", 18, 15, 22, 15)],
    "lock": [("rect", 5, 10, 14, 10, 2), ("line", 8, 10, 8, 8),
             ("line", 16, 10, 16, 8), ("line", 8, 8, 16, 8)],
    "mail": [("rect", 3, 5, 18, 14, 2), ("line", 3.5, 6.5, 12, 13), ("line", 20.5, 6.5, 12, 13)],
    "robot": [("rect", 5, 8, 14, 11, 2), ("line", 12, 8, 12, 5), ("dot", 12, 3.8, 1),
              ("dot", 9.25, 13, 1), ("dot", 14.75, 13, 1), ("line", 9.5, 16.5, 14.5, 16.5)],
    "gauge": [("ellipse", 12, 12, 8, 8), ("line", 12, 12, 15.5, 8.5), ("dot", 12, 12, 1.2)],

    # ---------------------------------------------------------- devices and UI
    "browser": [("rect", 2, 4, 20, 16, 2), ("line", 2, 9, 22, 9),
                ("dot", 5.2, 6.5, 0.7), ("dot", 7.8, 6.5, 0.7), ("dot", 10.4, 6.5, 0.7),
                ("line", 14, 6.5, 20, 6.5)],
    "window": [("rect", 3, 4, 18, 16, 2), ("line", 3, 9, 21, 9), ("line", 8, 9, 8, 20),
               ("line", 5.2, 6.5, 6.2, 6.5), ("line", 7.2, 6.5, 8.2, 6.5)],
    "smartphone": [("rect", 7, 2, 10, 20, 2), ("line", 10, 4.5, 14, 4.5), ("dot", 12, 19, 0.9)],
    "tablet": [("rect", 4, 2, 16, 20, 2), ("dot", 12, 19, 0.8)],
    "monitor": [("rect", 2, 4, 20, 13, 2), ("line", 12, 17, 12, 20), ("line", 8, 21, 16, 21)],
    "laptop": [("rect", 4, 5, 16, 10, 1), ("line", 2, 19, 22, 19),
               ("line", 5, 19, 6, 15), ("line", 19, 19, 18, 15)],
    "grid": [("rect", 3, 3, 7, 7, 1), ("rect", 14, 3, 7, 7, 1),
             ("rect", 3, 14, 7, 7, 1), ("rect", 14, 14, 7, 7, 1)],
    "type": [("line", 4, 5, 20, 5), ("line", 12, 5, 12, 19), ("line", 8, 19, 16, 19)],
    "layout": [("rect", 3, 4, 18, 16, 2), ("line", 3, 9, 21, 9), ("line", 9, 9, 9, 20)],
    "sidebar": [("rect", 3, 4, 18, 16, 2), ("line", 8, 4, 8, 20),
                ("line", 5, 8, 6, 8), ("line", 5, 11, 6, 11), ("line", 5, 14, 6, 14)],
    "menu": [("line", 4, 7, 20, 7), ("line", 4, 12, 20, 12), ("line", 4, 17, 20, 17)],
    "sliders": [("line", 3, 7, 21, 7), ("dot", 8, 7, 2),
                ("line", 3, 12, 21, 12), ("dot", 16, 12, 2),
                ("line", 3, 17, 21, 17), ("dot", 11, 17, 2)],
    "bell": [("line", 6, 17, 18, 17), ("line", 7, 17, 7, 10), ("line", 7, 10, 9, 6),
             ("line", 9, 6, 15, 6), ("line", 15, 6, 17, 10), ("line", 17, 10, 17, 17),
             ("line", 10, 20, 14, 20)],
    "message": [("rect", 3, 4, 18, 13, 2), ("line", 8, 17, 8, 21), ("line", 8, 21, 12, 17)],
    "calendar": [("rect", 3, 5, 18, 16, 2), ("line", 3, 9, 21, 9),
                 ("line", 8, 3, 8, 7), ("line", 16, 3, 16, 7),
                 ("dot", 8, 13, 0.8), ("dot", 12, 13, 0.8), ("dot", 16, 13, 0.8),
                 ("dot", 8, 16.5, 0.8), ("dot", 12, 16.5, 0.8)],
    "users": [("ellipse", 9, 8, 3.5, 3.5), ("trap", 3, 13, 12, 7, "up"),
              ("ellipse", 17, 9, 2.5, 2.5), ("line", 14.5, 15.5, 21, 15.5),
              ("line", 21, 15.5, 21, 20), ("line", 14.5, 20, 21, 20)],
    "heart": [("line", 12, 20, 4, 12), ("line", 4, 12, 4, 8), ("line", 4, 8, 8, 5),
              ("line", 8, 5, 12, 8), ("line", 12, 8, 16, 5), ("line", 16, 5, 20, 8),
              ("line", 20, 8, 20, 12), ("line", 20, 12, 12, 20)],
    "bookmark": [("line", 6, 3, 6, 21), ("line", 18, 3, 18, 21), ("line", 6, 3, 18, 3),
                 ("line", 6, 21, 12, 16), ("line", 18, 21, 12, 16)],
    "tag": [("line", 3, 3, 14, 3), ("line", 14, 3, 21, 10), ("line", 21, 10, 10, 21),
            ("line", 10, 21, 3, 14), ("line", 3, 14, 3, 3), ("dot", 8, 8, 1.2)],
    "folder": [("line", 3, 7, 9, 7), ("line", 9, 7, 11, 9), ("line", 11, 9, 21, 9),
               ("rect", 3, 7, 18, 13, 1)],
    "image": [("rect", 3, 4, 18, 16, 2), ("dot", 8, 9, 1.5),
              ("line", 4, 18, 10, 12), ("line", 10, 12, 14, 16),
              ("line", 14, 16, 17, 13), ("line", 17, 13, 20, 16)],
    "video": [("rect", 3, 6, 13, 12, 2), ("line", 16, 9, 21, 6),
              ("line", 21, 6, 21, 18), ("line", 21, 18, 16, 15)],
    "camera": [("rect", 3, 7, 18, 12, 2), ("ellipse", 12, 13, 4.5, 4.5),
               ("line", 8, 7, 9, 5), ("line", 9, 5, 15, 5), ("line", 15, 5, 16, 7),
               ("dot", 18, 10, 0.8)],
    "play": [("line", 8, 5, 19, 12), ("line", 19, 12, 8, 19), ("line", 8, 19, 8, 5)],
    "pause": [("rect", 7, 5, 3, 14, 1), ("rect", 14, 5, 3, 14, 1)],
    "plus": [("line", 12, 4, 12, 20), ("line", 4, 12, 20, 12)],
    "minus": [("line", 4, 12, 20, 12)],
    "close": [("line", 5, 5, 19, 19), ("line", 19, 5, 5, 19)],
    "checkcircle": [("ellipse", 12, 12, 9, 9), ("line", 7.5, 12, 10.5, 15),
                    ("line", 10.5, 15, 16.5, 9)],
    "alertcircle": [("ellipse", 12, 12, 9, 9), ("line", 12, 7, 12, 13), ("dot", 12, 17, 0.9)],
    "info": [("ellipse", 12, 12, 9, 9), ("line", 12, 11, 12, 17), ("dot", 12, 7.5, 0.9)],
    "arrowright": [("line", 4, 12, 20, 12), ("line", 14, 6, 20, 12), ("line", 20, 12, 14, 18)],
    "arrowleft": [("line", 4, 12, 20, 12), ("line", 10, 6, 4, 12), ("line", 4, 12, 10, 18)],
    "arrowup": [("line", 12, 4, 12, 20), ("line", 6, 10, 12, 4), ("line", 18, 10, 12, 4)],
    "arrowdown": [("line", 12, 4, 12, 20), ("line", 6, 14, 12, 20), ("line", 18, 14, 12, 20)],
    "chevronright": [("line", 9, 5, 16, 12), ("line", 16, 12, 9, 19)],
    "chevronleft": [("line", 15, 5, 8, 12), ("line", 8, 12, 15, 19)],
    "chevrondown": [("line", 5, 9, 12, 16), ("line", 12, 16, 19, 9)],
    "chevronup": [("line", 5, 15, 12, 8), ("line", 12, 8, 19, 15)],
    "external": [("rect", 4, 4, 16, 16, 2), ("line", 12, 12, 21, 3),
                 ("line", 14, 3, 21, 3), ("line", 21, 3, 21, 10)],
    "upload": [("line", 12, 20, 12, 6), ("line", 6, 12, 12, 6), ("line", 18, 12, 12, 6),
               ("line", 4, 17, 4, 21), ("line", 4, 21, 20, 21), ("line", 20, 21, 20, 17)],
    "download": [("line", 12, 4, 12, 18), ("line", 6, 12, 12, 18), ("line", 18, 12, 12, 18),
                 ("line", 4, 17, 4, 21), ("line", 4, 21, 20, 21), ("line", 20, 21, 20, 17)],
    "refresh": [("line", 12, 4, 18, 6), ("line", 18, 6, 20, 12), ("line", 20, 12, 18, 18),
                ("line", 18, 18, 12, 20), ("line", 12, 20, 6, 18), ("line", 6, 18, 4, 12),
                ("line", 4, 12, 6, 6), ("line", 6, 6, 10, 4.5),
                ("line", 9, 2, 12, 4), ("line", 12, 4, 9, 6)],
    "code": [("line", 8, 7, 3, 12), ("line", 3, 12, 8, 17),
             ("line", 16, 7, 21, 12), ("line", 21, 12, 16, 17),
             ("line", 14, 5, 10, 19)],
    "braces": [("line", 9, 3, 7, 3), ("line", 7, 3, 7, 9), ("line", 7, 9, 5, 12),
               ("line", 5, 12, 7, 15), ("line", 7, 15, 7, 21), ("line", 7, 21, 9, 21),
               ("line", 15, 3, 17, 3), ("line", 17, 3, 17, 9), ("line", 17, 9, 19, 12),
               ("line", 19, 12, 17, 15), ("line", 17, 15, 17, 21), ("line", 17, 21, 15, 21)],
    "gitbranch": [("dot", 6, 5, 2), ("dot", 6, 19, 2), ("dot", 18, 7, 2),
                  ("line", 6, 7, 6, 17), ("line", 6, 12, 12, 12),
                  ("line", 12, 12, 12, 9), ("line", 12, 9, 16, 7)],
    "gitmerge": [("dot", 6, 5, 2), ("dot", 6, 19, 2), ("dot", 18, 12, 2),
                 ("line", 6, 7, 6, 17), ("line", 6, 12, 12, 12), ("line", 12, 12, 16, 12)],
    "package": [("line", 4, 7, 12, 3), ("line", 12, 3, 20, 7), ("line", 20, 7, 20, 17),
                ("line", 20, 17, 12, 21), ("line", 12, 21, 4, 17), ("line", 4, 17, 4, 7),
                ("line", 4, 7, 12, 11), ("line", 12, 11, 20, 7), ("line", 12, 11, 12, 21)],
    "server": [("rect", 3, 4, 18, 5, 1), ("rect", 3, 10, 18, 5, 1), ("rect", 3, 16, 18, 4, 1),
               ("dot", 18, 6.5, 0.6), ("dot", 18, 12.5, 0.6), ("dot", 18, 18, 0.6)],
    "container": [("hex", 3, 3, 18, 18), ("line", 8, 8, 16, 8), ("line", 8, 8, 8, 16),
                  ("line", 8, 16, 16, 16), ("line", 16, 16, 16, 8)],
    "kubernetes": [("hex", 3, 3, 18, 18), ("line", 12, 6, 12, 18),
                   ("line", 7, 9, 17, 15), ("line", 7, 15, 17, 9), ("dot", 12, 12, 1.2)],
    "route": [("dot", 4, 18, 2), ("dot", 20, 6, 2), ("line", 6, 18, 12, 18),
              ("line", 12, 18, 12, 10), ("line", 12, 10, 18, 10), ("line", 18, 10, 18, 8)],
    "workflow": [("rect", 3, 3, 7, 7, 1), ("rect", 14, 3, 7, 7, 1),
                 ("rect", 3, 14, 7, 7, 1), ("rect", 14, 14, 7, 7, 1),
                 ("line", 10, 6.5, 14, 6.5), ("line", 17.5, 10, 17.5, 14),
                 ("line", 10, 17.5, 14, 17.5), ("line", 6.5, 10, 6.5, 14)],
    "plug": [("line", 9, 3, 9, 9), ("line", 15, 3, 15, 9),
             ("rect", 6, 9, 12, 7, 2), ("line", 12, 16, 12, 21)],
    "webhook": [("ellipse", 12, 5, 2.5, 2.5), ("ellipse", 5, 19, 2.5, 2.5),
                ("ellipse", 19, 19, 2.5, 2.5), ("line", 10.5, 7, 7, 16),
                ("line", 13.5, 7, 17, 16), ("line", 7.5, 19, 16.5, 19)],
    "queue": [("line", 6, 5, 21, 5), ("line", 6, 12, 21, 12), ("line", 6, 19, 21, 19),
              ("dot", 3, 5, 0.8), ("dot", 3, 12, 0.8), ("dot", 3, 19, 0.8)],
    "bolt": [("line", 13, 2, 6, 13), ("line", 6, 13, 11, 13), ("line", 11, 13, 9, 22),
             ("line", 9, 22, 18, 11), ("line", 18, 11, 13, 11), ("line", 13, 11, 15, 2)],
    "shieldcheck": [("line", 12, 2, 20, 5), ("line", 20, 5, 20, 12), ("line", 20, 12, 12, 21),
                    ("line", 12, 21, 4, 12), ("line", 4, 12, 4, 5), ("line", 4, 5, 12, 2),
                    ("line", 8.5, 11, 11, 13.5), ("line", 11, 13.5, 15.5, 8.5)],
    "fingerprint": [("ellipse", 12, 12, 5, 7), ("ellipse", 12, 12, 3, 4),
                    ("ellipse", 12, 12, 1, 1.5), ("line", 5, 9, 5, 15),
                    ("line", 19, 9, 19, 15), ("line", 8, 19, 9, 21)],
    "activity": [("line", 3, 12, 7, 12), ("line", 7, 12, 9, 6), ("line", 9, 6, 13, 18),
                 ("line", 13, 18, 15, 12), ("line", 15, 12, 21, 12)],
    "linechart": [("line", 3, 20, 21, 20), ("line", 3, 4, 3, 20),
                  ("line", 6, 16, 10, 12), ("line", 10, 12, 14, 15), ("line", 14, 15, 20, 7)],
    "pie": [("ellipse", 12, 12, 8, 8), ("line", 12, 12, 12, 4), ("line", 12, 12, 18, 16)],
    "table": [("rect", 3, 4, 18, 16, 2), ("line", 3, 9, 21, 9), ("line", 3, 14, 21, 14),
              ("line", 9, 9, 9, 20), ("line", 15, 9, 15, 20)],
    "list": [("line", 8, 6, 20, 6), ("line", 8, 12, 20, 12), ("line", 8, 18, 20, 18),
             ("dot", 4, 6, 0.8), ("dot", 4, 12, 0.8), ("dot", 4, 18, 0.8)],
    "sparkles": [("line", 12, 3, 12, 13), ("line", 7, 8, 17, 8),
                 ("line", 8.5, 4.5, 15.5, 11.5), ("line", 15.5, 4.5, 8.5, 11.5),
                 ("line", 18, 14, 18, 20), ("line", 15, 17, 21, 17)],
    "rocket": [("line", 12, 2, 17, 8), ("line", 17, 8, 17, 14), ("line", 17, 14, 12, 20),
               ("line", 12, 20, 7, 14), ("line", 7, 14, 7, 8), ("line", 7, 8, 12, 2),
               ("ellipse", 12, 9, 2, 2), ("line", 7, 12, 3, 16), ("line", 3, 16, 7, 18),
               ("line", 17, 12, 21, 16), ("line", 21, 16, 17, 18)],
    "compass": [("ellipse", 12, 12, 9, 9), ("line", 12, 12, 16, 8),
                ("line", 12, 12, 8, 16), ("dot", 12, 12, 1)],
    "home": [("line", 3, 11, 12, 3), ("line", 12, 3, 21, 11),
             ("line", 5, 10, 5, 21), ("line", 19, 10, 19, 21),
             ("line", 5, 21, 19, 21), ("rect", 10, 14, 4, 7, 0)],
    "mappin": [("ellipse", 12, 10, 5, 5), ("line", 8, 14, 12, 21),
               ("line", 16, 14, 12, 21), ("dot", 12, 10, 1.2)],
    "sun": [("ellipse", 12, 12, 5, 5), ("line", 12, 2, 12, 4), ("line", 12, 20, 12, 22),
            ("line", 2, 12, 4, 12), ("line", 20, 12, 22, 12),
            ("line", 5, 5, 6.5, 6.5), ("line", 17.5, 17.5, 19, 19),
            ("line", 5, 19, 6.5, 17.5), ("line", 17.5, 6.5, 19, 5)],
    "creditcard": [("rect", 2, 5, 20, 14, 2), ("line", 2, 9, 22, 9), ("line", 5, 15, 9, 15)],
    "cart": [("line", 3, 4, 5, 4), ("line", 5, 4, 8, 16), ("line", 8, 16, 19, 16),
             ("line", 19, 16, 21, 8), ("line", 7, 8, 21, 8),
             ("dot", 9, 20, 1.2), ("dot", 18, 20, 1.2)],
    "trash": [("line", 4, 6, 20, 6), ("line", 9, 6, 9, 3), ("line", 15, 6, 15, 3),
              ("line", 6, 6, 7, 21), ("line", 18, 6, 17, 21), ("line", 7, 21, 17, 21),
              ("line", 10, 10, 10, 17), ("line", 14, 10, 14, 17)],
    "pencil": [("line", 3, 21, 7, 20), ("line", 7, 20, 20, 7), ("line", 20, 7, 17, 4),
               ("line", 17, 4, 4, 17), ("line", 4, 17, 3, 21)],
    "copy": [("rect", 3, 3, 12, 12, 1), ("rect", 9, 9, 12, 12, 1)],
    "save": [("rect", 3, 3, 18, 18, 2), ("rect", 7, 3, 10, 6, 1), ("rect", 7, 13, 10, 8, 1)],
    "flask": [("line", 9, 3, 9, 9), ("line", 15, 3, 15, 9), ("line", 9, 9, 4, 19),
              ("line", 15, 9, 20, 19), ("line", 4, 19, 20, 19), ("line", 7, 15, 17, 15)],
    "siren": [("line", 6, 18, 18, 18), ("line", 7, 18, 7, 11), ("line", 7, 11, 9, 7),
              ("line", 9, 7, 15, 7), ("line", 15, 7, 17, 11), ("line", 17, 11, 17, 18),
              ("line", 10, 21, 14, 21), ("line", 12, 3, 12, 5),
              ("line", 7, 5, 8, 6), ("line", 17, 5, 16, 6)],
    "wifi": [("dot", 12, 19, 1.2), ("line", 9, 15, 12, 12), ("line", 12, 12, 15, 15),
             ("line", 6, 12, 12, 7), ("line", 12, 7, 18, 12),
             ("line", 3, 9, 12, 2), ("line", 12, 2, 21, 9)],
    "battery": [("rect", 3, 8, 16, 8, 2), ("line", 21, 10, 21, 14), ("line", 6, 10, 6, 14)],
    "mic": [("rect", 9, 3, 6, 11, 3), ("line", 6, 12, 6, 14), ("line", 18, 12, 18, 14),
            ("line", 6, 14, 18, 14), ("line", 12, 14, 12, 20), ("line", 8, 20, 16, 20)],
    "volume": [("line", 4, 9, 8, 9), ("line", 8, 9, 12, 5), ("line", 12, 5, 12, 19),
               ("line", 12, 19, 8, 15), ("line", 8, 15, 4, 15), ("line", 4, 15, 4, 9),
               ("line", 15, 9, 17, 12), ("line", 17, 12, 15, 15)],
    "printer": [("rect", 6, 3, 12, 6, 1), ("rect", 3, 9, 18, 8, 2),
                ("rect", 7, 14, 10, 7, 1), ("dot", 17, 12, 0.7)],
    "tv": [("rect", 2, 5, 20, 13, 2), ("line", 12, 18, 12, 21), ("line", 8, 21, 16, 21)],
    "watch": [("rect", 7, 6, 10, 12, 3), ("line", 9, 6, 9, 3), ("line", 15, 6, 15, 3),
              ("line", 9, 18, 9, 21), ("line", 15, 18, 15, 21),
              ("line", 12, 9, 12, 12), ("line", 12, 12, 14, 13)],
    "split": [("line", 5, 5, 5, 19), ("line", 5, 12, 12, 12),
              ("line", 12, 12, 19, 6), ("line", 12, 12, 19, 18),
              ("dot", 19, 6, 1.5), ("dot", 19, 18, 1.5)],
    "merge": [("line", 5, 6, 5, 18), ("line", 5, 6, 12, 6), ("line", 5, 18, 12, 18),
              ("line", 12, 6, 19, 12), ("line", 12, 18, 19, 12), ("dot", 19, 12, 1.5)],
}

# Convenience aliases: one shape, several names the model is likely to use.
ICONS["api"] = ICONS["plug"]
ICONS["database"] = ICONS["db"]
ICONS["function"] = ICONS["code"]
ICONS["settings"] = ICONS["gear"]
ICONS["notifications"] = ICONS["bell"]
ICONS["dashboard"] = ICONS["layout"]
ICONS["mobile"] = ICONS["smartphone"]
ICONS["desktop"] = ICONS["monitor"]
ICONS["devops"] = ICONS["kubernetes"]
ICONS["cloud-service"] = ICONS["cloud"]
ICONS["microservice"] = ICONS["server"]
ICONS["worker"] = ICONS["gear"]
ICONS["cron"] = ICONS["clock"]
ICONS["webhook-endpoint"] = ICONS["webhook"]

# Suggested semantic mapping (a convenience, not a rule).
MEANING = {
    "db": "data store, storage, gateway writing state",
    "search": "detection, investigation, query",
    "filter": "triage, gate, decision point",
    "file": "case file, document, record",
    "gear": "orchestrator, engine, processing",
    "scale": "verdict, policy, evaluation",
    "user": "human actor, approval",
    "shield": "security, protection",
    "bug": "incident, defect, threat",
    "target": "hunt, proactive scan",
    "globe": "threat intel, external feed",
    "eye": "forensics, observation, monitoring",
    "network": "root cause, topology, graph",
    "clock": "schedule, SLA, time window",
    "alert": "warning, risk",
    "check": "success, validated",
    "xcircle": "rejected, blocked",
    "key": "secret, credential, access",
    "cloud": "cloud, external service",
    "terminal": "CLI, agent runtime",
    "chart": "metrics, analytics",
    "layers": "stack, tiers",
    "cpu": "compute, model, inference",
    "lock": "policy, constraint",
    "mail": "notification, report",
    "robot": "agent, bot, automation",
    "gauge": "progress, health",
    "browser": "web client, dashboard, storefront",
    "smartphone": "mobile app, PWA, responsive view",
    "server": "service, API, backend",
    "container": "container, deployment unit",
    "kubernetes": "cluster, orchestration",
    "bolt": "cache, speed, event",
    "sparkles": "AI, generation, polish",
    "activity": "health, latency, pulse",
    "creditcard": "billing, payment, plan",
    "shieldcheck": "compliance, verified security",
    "gitbranch": "branch, preview deployment",
    "workflow": "pipeline, automation",
    "queue": "queue, backlog, jobs",
    "route": "routing, request path",
}


def names():
    return sorted(ICONS)


def cells(name, x, y, size=30, color=DEFAULT_COLOR, width=2.0, prefix="ic"):
    """Compose the icon inside the (x, y, size, size) box as native draw.io cells.

    Returns (vertex_cells, edge_cells); both must be added to the document
    (edges before vertices for correct z-order).
    """
    if name not in ICONS:
        raise KeyError(f"unknown icon '{name}'. available: {', '.join(names())}")
    k = size / 24.0
    V, E = [], []

    def px(v):
        return round(x + v * k, 1)

    def py(v):
        return round(y + v * k, 1)

    for i, p in enumerate(ICONS[name]):
        kind, cid = p[0], f"{prefix}_{i}"
        stroke = f"html=1;fillColor=none;strokeColor={color};strokeWidth={width};"
        if kind == "ellipse":
            _, cx, cy, rx, ry = p
            V.append(f'<mxCell id="{cid}" value="" style="ellipse;{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(cx - rx)}" y="{py(cy - ry)}" width="{round(2 * rx * k, 1)}" '
                     f'height="{round(2 * ry * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "dot":
            _, cx, cy, r = p
            V.append(f'<mxCell id="{cid}" value="" style="ellipse;html=1;fillColor={color};'
                     f'strokeColor={color};strokeWidth={width};" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(cx - r)}" y="{py(cy - r)}" width="{round(2 * r * k, 1)}" '
                     f'height="{round(2 * r * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "line":
            _, x1, y1, x2, y2 = p
            E.append(f'<mxCell id="{cid}" style="endArrow=none;html=1;strokeWidth={width};'
                     f'strokeColor={color};rounded=0;" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{px(x1)}" y="{py(y1)}" as="sourcePoint"/>'
                     f'<mxPoint x="{px(x2)}" y="{py(y2)}" as="targetPoint"/></mxGeometry></mxCell>')
        elif kind == "rect":
            _, rx0, ry0, w, h, r = p
            arc = "arcSize=10;" if r else ""
            V.append(f'<mxCell id="{cid}" value="" style="rounded={1 if r else 0};{arc}{stroke}" '
                     f'vertex="1" parent="1"><mxGeometry x="{px(rx0)}" y="{py(ry0)}" '
                     f'width="{round(w * k, 1)}" height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "tri":
            _, tx, ty, w, h, direction = p
            d = f"direction={direction};" if direction in ("south", "east", "west") else ""
            V.append(f'<mxCell id="{cid}" value="" style="shape=triangle;{d}{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(tx)}" y="{py(ty)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "trap":
            _, tx, ty, w, h, direction = p
            flip = "flipV=1;" if direction == "down" else ""
            V.append(f'<mxCell id="{cid}" value="" style="shape=trapezoid;{flip}{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(tx)}" y="{py(ty)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "para":
            _, qx, qy, w, h = p
            V.append(f'<mxCell id="{cid}" value="" style="shape=parallelogram;{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(qx)}" y="{py(qy)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "cyl":
            _, cxx, cyy, w, h = p
            V.append(f'<mxCell id="{cid}" value="" style="shape=cylinder3;whiteSpace=wrap;html=1;'
                     f'boundedLbl=1;backgroundOutline=1;size={max(3, round(4 * k))};fillColor=none;'
                     f'strokeColor={color};strokeWidth={width};" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(cxx)}" y="{py(cyy)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "cloud":
            _, clx, cly, w, h = p
            V.append(f'<mxCell id="{cid}" value="" style="shape=cloud;{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(clx)}" y="{py(cly)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "hex":
            _, hx, hy, w, h = p
            V.append(f'<mxCell id="{cid}" value="" style="shape=hexagon;{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(hx)}" y="{py(hy)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "rhomb":
            _, qx, qy, w, h = p
            V.append(f'<mxCell id="{cid}" value="" style="shape=rhombus;{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(qx)}" y="{py(qy)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "doc":
            _, dx, dy, w, h = p
            V.append(f'<mxCell id="{cid}" value="" style="shape=document;{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(dx)}" y="{py(dy)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        elif kind == "cube":
            _, cx0, cy0, w, h = p
            V.append(f'<mxCell id="{cid}" value="" style="shape=cube;{stroke}" vertex="1" parent="1">'
                     f'<mxGeometry x="{px(cx0)}" y="{py(cy0)}" width="{round(w * k, 1)}" '
                     f'height="{round(h * k, 1)}" as="geometry"/></mxCell>')
        else:
            raise ValueError(f"unknown primitive {kind}")
    return V, E
