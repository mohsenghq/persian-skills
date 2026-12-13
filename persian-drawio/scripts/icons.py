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


}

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
