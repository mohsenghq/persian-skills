"""Golden reference 2: a Persian SaaS product poster in the modern theme.

What this example demonstrates, end to end:

* product surfaces (browser, phone, terminal) drawn as background chrome
* the modern card anatomy: surface, icon tile, title, description, rows, badge
* a five-layer request path with declared, gated arrows
* a design-system strip: colour tokens, type scale, real UI components
* Persian RTL labels with Vazirmatn and logical alignment
* the 8pt spacing rhythm and the 6/10/14 radius scale

Run:
    python3 example_saas_console.py /tmp/opencode/saas.drawio
    ~/.agents/skills/persian-drawio/scripts/export.sh /tmp/opencode/saas.drawio /tmp/opencode/saas.png 2
Then read the PNG, not just the XML.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diagram import Diagram

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/opencode/saas-console.drawio"

W, H = 2000, 1560
d = Diagram("saas-console", W, H, theme="modern")

# ---------------------------------------------------------------- background
d.blob(0, 0, 920, 700, "#eef2ff")
d.blob(1300, 0, 700, 560, "#f5f3ff")
d.blob(0, 1080, 620, 480, "#ecfdf5")

# ---------------------------------------------------------------- header
d.section_header(
    80, 54, 1840,
    "معماری محصول / دسامبر ۲۰۲۶",
    "پلتفرم SaaS با Next.js",
    "از مرورگر تا پایگاه داده، با لایه‌های روشن و مسیرهای قابل ردیابی",
    meta=["نسخه ۲.۰", "RTL", "App Router"],
)

# ---------------------------------------------------------------- 01 surfaces
d.text("s1", 80, 206, 1840, 22, "۰۱ / سطوح محصول", fs=14,
       color=d.tokens["accent"], bold=True)

# browser
bx, by, bw, bh = 940, 246, 980, 370
cx, cy, cw, ch = d.browser_frame(bx, by, bw, bh, url="app.acme.dev/dashboard")
ax, ay, aw, ah = d.app_shell(
    cx, cy, cw, ch, title="Acme", sidebar=170,
    nav=[("داشبورد", "dashboard"), ("مشتریان", "users"), ("صورت‌حساب", "creditcard"),
         ("گزارش‌ها", "chart"), ("تنظیمات", "settings")],
    active="داشبورد",
)

# KPI row, first metric on the right (RTL order)
kw = (aw - 20) / 3
d.kpi_card("k1", ax + 2 * (kw + 10), ay, kw, 68, "درآمد ماه", "$۱۲٫۴k", "+۱۸٪")
d.kpi_card("k2", ax + kw + 10, ay, kw, 68, "کاربر فعال", "۸٫۴k", "+۶٪")
d.kpi_card("k3", ax, ay, kw, 68, "نرخ تبدیل", "۳٫۲٪", "+۰٫۴")

# table on the trailing (left) side, chart on the leading (right) side
d.table_card("table", ax, ay + 78, 300, 120,
             rows=[("Pro", "فعال", "۱۹۹"), ("Team", "فعال", "۴۹۹")],
             title="پلن‌های فعال", headers=("پلن", "وضعیت", "تومان"))
d.bar_chart("chart", ax + 312, ay + 78, 434, 120,
            values=[4, 5, 4, 7, 6, 9], labels=["فر", "ار", "خر", "تی", "مه", "شه"],
            title="رشد هفتگی", accent="accent")

# phone
px, py, pw, ph = 690, 246, 220, 370
pcx, pcy, pcw, pch = d.phone_frame(px, py, pw, ph)
d.text("ph_h", pcx, pcy, pcw - 32, 24, "کیف پول", fs=16, color=d.tokens["ink"], bold=True)
d.avatar("ph_av", pcx, pcy + 2, 24, "م", kind="accentSolid")
d.box("ph_bal", pcx, pcy + 32, pcw, 82, "موجودی", "۱۲٫۴ میلیون تومان",
      kind="accentSolid", fs=14, role_fs=22, fg="#c7d2fe", role_color="#ffffff")
d.text("ph_t1", pcx, pcy + 124, pcw, 20, "تراکنش‌های اخیر", fs=14, color=d.tokens["muted"])

d.list_row("ph_r1", pcx, pcy + 146, pcw, "خرید آنلاین", sub="امروز / ۱۴:۲۰",
           value="-۲۴۰", icon="cart")
d.list_row("ph_r2", pcx, pcy + 192, pcw, "واریز حقوق", sub="دیروز / ۰۹:۰۰",
           value="+۱۸m", icon="arrowdown", divider=True)

# bottom nav (home is the active tab, at the leading/right edge)
d._bg_line("ph_nav_l", pcx, pcy + pch - 28, pcx + pcw, pcy + pch - 28,
           d.tokens["border"], 1)
for i, ic in enumerate(("home", "search", "user")):
    d.icon(f"ph_n{i}", ic, pcx + pcw - 28 - i * 74, pcy + pch - 22, 16,
           color=d.tokens["accent"] if i == 0 else d.tokens["muted"])

# terminal
d.terminal_card(80, 246, 580, 370, title="zsh / acme", lines=[
    ("$ pnpm dev", "#e2e8f0"),
    ("next dev --turbopack", "#94a3b8"),
    ("ready in 1.2s", "#a7f3d0"),
    ("local: http://localhost:3000", "#e2e8f0"),
    ("compiled /dashboard in 480ms", "#94a3b8"),
    ("GET /api/health 200 12ms", "#a7f3d0"),
    ("warn: hydration mismatch (fixed)", "#fde68a"),
    ("refresh /dashboard", "#94a3b8"),
    ("ready for requests", "#e2e8f0"),
])

# captions
d.text("cap1", 940, 626, 980, 22, "دسکتاپ / App Router و RSC", fs=14,
       color=d.tokens["muted"], bold=True)
d.text("cap2", 690, 626, 220, 22, "موبایل / PWA", fs=14,
       color=d.tokens["muted"], bold=True)
d.text("cap3", 80, 626, 580, 22, "خط فرمان / Turbopack", fs=14,
       color=d.tokens["muted"], bold=True)

# ---------------------------------------------------------------- 02 request path
d.text("s2", 80, 692, 1840, 22, "۰۲ / مسیر درخواست", fs=14,
       color=d.tokens["accent"], bold=True)

cards = [
    ("c_client", 1600, "کلاینت", "مرورگر، PWA و دسترس‌پذیری", "browser", "info",
     [("RSC Payload", "layers"), ("Streaming", "activity"), ("a11y AA", "checkcircle")],
     "HTTPS", "۰۱"),
    ("c_edge", 1220, "Edge", "CDN، امنیت و مسیریابی", "globe", "violet",
     [("CDN Cache", "bolt"), ("WAF", "shieldcheck"), ("Bot Shield", "shield")],
     "TLS 1.3", "۰۲"),
    ("c_next", 840, "Next.js", "App Router و Server Actions", "layers", "accent",
     [("Server Actions", "code"), ("Route Handlers", "route"), ("ISR", "refresh")],
     "RSC", "۰۳"),
    ("c_svc", 460, "سرویس‌ها", "منطق دامنه و پردازش", "server", "warning",
     [("Auth", "key"), ("Billing", "creditcard"), ("Jobs", "queue")],
     "RPC", "۰۴"),
    ("c_data", 80, "داده", "ذخیره‌سازی، کش و فایل", "db", "success",
     [("Postgres", "database"), ("Redis", "bolt"), ("S3", "cloud")],
     "SQL", "۰۵"),
]
for cid, x, title, desc, icon, accent, items, badge, meta in cards:
    d.card(cid, x, 742, 320, 240, title, desc, icon=icon, kind="surface",
           accent=accent, items=items, badge=badge, badge_kind="muted",
           meta=meta, pad=18, tile=44)

for i, (src, tgt) in enumerate((("c_client", "c_edge"), ("c_edge", "c_next"),
                                ("c_next", "c_svc"), ("c_svc", "c_data"))):
    x1 = d.boxes[src][0]
    x2 = d.boxes[tgt][0] + d.boxes[tgt][2]
    d.edge(f"e{i}", src, tgt, [(x1, 862), (x2, 862)], clear=12)

for i, (label, x) in enumerate((("HTTPS", 1544), ("RSC", 1164), ("RPC", 784), ("SQL", 404))):
    d.text(f"proto{i}", x, 830, 52, 20, label, fs=14, color=d.tokens["subtle"],
           align="center", rtl=False)

d.callout(
    "contract", 80, 1030, 1840, 78,
    "قرارداد هر لایه روشن است",
    "کلاینت فقط RSC می‌گیرد، Edge کش می‌کند، Next.js هماهنگ می‌کند، "
    "سرویس‌ها مالک دامنه‌اند و داده فقط از مسیر سرویس خوانده می‌شود.",
    kind="accent", icon="shieldcheck",
)

# ---------------------------------------------------------------- 03 design system
d.text("s3", 80, 1152, 1840, 22, "۰۳ / سیستم طراحی", fs=14,
       color=d.tokens["accent"], bold=True)

# colour tokens
d.card("tokens", 80, 1202, 560, 260, "توکن‌های رنگ",
       "شش توکن پایه برای هر سطح", icon="sliders", kind="surface", accent="accent",
       pad=18, tile=44)
swatches = [
    ("#f1f5f9", "Surface", "#f1f5f9"),
    ("#e2e8f0", "Border", "#e2e8f0"),
    ("#eef2ff", "Soft", "#eef2ff"),
    ("#4f46e5", "Accent", "#4f46e5"),
    ("#ecfdf5", "Success", "#ecfdf5"),
    ("#fff1f2", "Danger", "#fff1f2"),
]
for i, (color, name, hexv) in enumerate(swatches):
    sx = 588 - i * 86
    d.swatch(f"sw{i}", sx, 1300, color, name, hexv, size=34)

# type scale
d.card("type", 670, 1202, 560, 260, "مقیاس تایپ",
       "یک خانواده، چهار سطح", icon="type", kind="surface", accent="violet",
       pad=18, tile=44)
d.text("ty_d", 1102, 1300, 110, 60, "Aa", fs=44, color=d.tokens["ink"], bold=True, rtl=False)
d.text("ty_h", 688, 1298, 392, 30, "تیتر ۲۴", fs=24, color=d.tokens["ink"], bold=True)
d.text("ty_b", 688, 1336, 392, 26, "متن ۱۶ برای پاراگراف", fs=16, color=d.tokens["muted"])
d.text("ty_s", 688, 1368, 392, 22, "زیرنویس ۱۴ برای توضیح", fs=14, color=d.tokens["subtle"])
d.text("ty_m", 688, 1412, 392, 22, "Vazirmatn / 400 / 700", fs=14,
       color=d.tokens["subtle"], rtl=False)

# components
d.card("comp", 1260, 1202, 660, 260, "کامپوننت‌ها",
       "حالت‌ها و سلسله‌مراتب", icon="grid", kind="surface", accent="success",
       pad=18, tile=44)
d.button("btn1", 1742, 1312, 160, 40, "ذخیره تغییرات", kind="accentSolid")
d.button("btn2", 1620, 1312, 110, 40, "انصراف", outline=True)
d.badge("bd1", 1544, 1319, "فعال", kind="success", w=64, h=26)
d.badge("bd2", 1454, 1319, "پیش‌نویس", kind="warning", w=78, h=26)
d.avatar("av1", 1278, 1318, 28, "م", kind="accentSolid")
d.input("inp", 1602, 1364, 300, 40, "جست‌وجو در پروژه...", icon="search")
d.toggle("tg", 1278, 1373, on=True)
d.progress("pr", 1602, 1420, 300, "آپلود فایل‌ها", 68, kind="accent")

# ---------------------------------------------------------------- footer
d.divider(80, 1494, 1840)
d.text("ft1", 80, 1502, 1300, 24,
       "طراحی‌شده با اسکیل draw.io فارسی / Vazirmatn + Next.js",
       fs=14, color=d.tokens["subtle"])
d.text("ft2", 1740, 1502, 180, 24, "۰۱ / ۰۱", fs=14, color=d.tokens["subtle"],
       align="right", rtl=False)

print(d.check())
d.save(OUT)
print(OUT)
