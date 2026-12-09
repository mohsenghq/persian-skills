"""Design tokens for the draw.io builder.

Two themes share one API:

* ``classic``: the original draw.io pastel palette, 2-tuple entries
  ``(fill, stroke)``. Kept for every existing diagram.
* ``modern``: a Next.js / shadcn style system, 4-tuple entries
  ``(fill, stroke, text, subtext)``. Near-white surfaces, one indigo accent,
  semantic emerald / amber / rose / sky / violet roles, 8pt spacing.

Rules that the builder and visual_lint enforce:

* a shape takes its colours from exactly one semantic role, never ad-hoc hex
* text contrast is at least 4.5:1 on normal labels and 3:1 on large bold labels
* the radius scale is 6 / 10 / 14 / 20, the stroke scale is 1 / 1.5 / 2
* the spacing scale is 4 / 8 / 12 / 16 / 20 / 24 / 32 / 40 / 48 / 64 / 80

The palette is intentionally small. If a diagram needs another colour, it
needs another semantic role, not a new hex value.
"""

# ---------------------------------------------------------------- classic
CLASSIC_PALETTE = {
    "user":     ("#fff2cc", "#d6b656"),  # emphasis / person / focus
    "id":       ("#dae8fc", "#6c8ebf"),  # service / process
    "auto":     ("#ffe6cc", "#d79b00"),  # infra / gateway / external
    "plat":     ("#d5e8d4", "#82b366"),  # data / output
    "infra":    ("#f5f5f5", "#999999"),  # neutral / annotation / chips
    "manual":   ("#f8cecc", "#b85450"),  # danger / human
    "decision": ("#e1d5e7", "#9673a6"),  # triage / verdict / gate
    "card":     ("#ffffff", "#cccccc"),  # nested surface
}

# ---------------------------------------------------------------- modern
# Neutral scale (slate) and the single accent (indigo). Every semantic role
# below is a tinted surface plus a saturated stroke and two text inks.
MODERN_PALETTE = {
    "surface":     ("#ffffff", "#e2e8f0", "#0f172a", "#64748b"),
    "muted":       ("#f8fafc", "#e2e8f0", "#334155", "#64748b"),
    "accent":      ("#eef2ff", "#c7d2fe", "#312e81", "#4f46e5"),
    "accentSolid": ("#4f46e5", "#4338ca", "#ffffff", "#e0e7ff"),
    "success":     ("#ecfdf5", "#a7f3d0", "#065f46", "#047857"),
    "warning":     ("#fffbeb", "#fde68a", "#78350f", "#b45309"),
    "danger":      ("#fff1f2", "#fecdd3", "#881337", "#be123c"),
    "info":        ("#f0f9ff", "#bae6fd", "#0c4a6e", "#0369a1"),
    "violet":      ("#f5f3ff", "#ddd6fe", "#4c1d95", "#6d28d9"),
    "dark":        ("#0f172a", "#0f172a", "#f8fafc", "#94a3b8"),
    "ink":         ("#18181b", "#18181b", "#ffffff", "#d4d4d8"),
    "card":        ("#ffffff", "#e2e8f0", "#0f172a", "#64748b"),
    "canvas":      ("#f8fafc", "#f1f5f9", "#0f172a", "#64748b"),
    # legacy names map to modern roles, so old builders keep working
    "user":        ("#fffbeb", "#fde68a", "#78350f", "#b45309"),
    "id":          ("#f0f9ff", "#bae6fd", "#0c4a6e", "#0369a1"),
    "auto":        ("#eef2ff", "#c7d2fe", "#312e81", "#4f46e5"),
    "plat":        ("#ecfdf5", "#a7f3d0", "#065f46", "#047857"),
    "infra":       ("#f8fafc", "#e2e8f0", "#334155", "#64748b"),
    "manual":      ("#fff1f2", "#fecdd3", "#881337", "#be123c"),
    "decision":    ("#f5f3ff", "#ddd6fe", "#4c1d95", "#6d28d9"),
}

NEUTRAL = {
    0:   "#ffffff",
    50:  "#f8fafc",
    100: "#f1f5f9",
    200: "#e2e8f0",
    300: "#cbd5e1",
    400: "#94a3b8",
    500: "#64748b",
    600: "#475569",
    700: "#334155",
    800: "#1e293b",
    900: "#0f172a",
}

INDIGO = {
    50:  "#eef2ff",
    100: "#e0e7ff",
    200: "#c7d2fe",
    400: "#818cf8",
    500: "#6366f1",
    600: "#4f46e5",
    700: "#4338ca",
}

SPACE = (4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80)
RADIUS = {"sm": 6, "md": 10, "lg": 14, "xl": 20, "pill": 999}
TYPE = {"display": 36, "h1": 30, "h2": 24, "h3": 20, "body": 16, "small": 14, "micro": 14}
STROKE = (1, 1.5, 2)

THEMES = {
    "classic": {
        "palette": CLASSIC_PALETTE,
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
    },
    "modern": {
        "palette": MODERN_PALETTE,
        "canvas": "#f8fafc",
        "surface": "#ffffff",
        "surfaceAlt": "#f8fafc",
        "border": "#e2e8f0",
        "borderStrong": "#cbd5e1",
        "ink": "#0f172a",
        "muted": "#64748b",
        "subtle": "#94a3b8",
        "accent": "#4f46e5",
        "accentSoft": "#eef2ff",
        "icon": "#4f46e5",
        "mono": "JetBrains Mono",
    },
}


def role(theme, name):
    """Return ``(fill, stroke, text, subtext)`` for a role, padding 2-tuples."""
    entry = THEMES[theme]["palette"][name]
    if len(entry) == 2:
        t = THEMES[theme]
        return entry[0], entry[1], t["ink"], t["muted"]
    return entry


def all_colors(theme):
    """Every token colour, used by visual_lint's palette audit."""
    out = set()
    for entry in THEMES[theme]["palette"].values():
        out.update(c for c in entry if c and c.startswith("#"))
    for key, value in THEMES[theme].items():
        if isinstance(value, str) and value.startswith("#"):
            out.add(value)
    out.update(NEUTRAL.values())
    out.update(INDIGO.values())
    return out
