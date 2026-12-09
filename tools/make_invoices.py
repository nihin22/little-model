"""Generate the game's fictional invoices as real files: text PDFs, scanned PDFs (an image inside a PDF) and photos (JPG).

Run from the little-model folder:  python tools/make_invoices.py
Writes invoices/*.pdf, invoices/*.jpg and invoices/manifest.json (the correct answers, used only to score the game).
All companies, people and numbers are fictional; supplier names are only used as realistic examples of who sends invoices.
"""
import json
import math
import random
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "invoices"
OUT.mkdir(exist_ok=True)
FONTS = Path(r"C:\Windows\Fonts")
rng = random.Random(20261209)

MEALS = "Meals & entertainment"
# supplier, address, account, Bo's habit, layout, item descriptions, amount range (incl. VAT), file kind weights
SUPPLIERS = [
    ("Ejendomsselskabet Nord A/S", "Vestergade 12, 5000 Odense C", "Rent", "Rent", "A", ["Husleje {month} kontorlokaler", "Fællesudgifter {month}"], (18500, 21000), "text"),
    ("Microsoft Ireland Operations Ltd", "One Microsoft Place, Dublin 18, Ireland", "Software & IT", "Software & IT", "D", ["Microsoft 365 Business Standard", "Azure consumption"], (300, 2400), "text"),
    ("Google Cloud EMEA Limited", "Velasco, Clanwilliam Place, Dublin 2, Ireland", "Software & IT", "Software & IT", "D", ["Google Workspace Business Starter", "Google Cloud storage"], (150, 900), "text"),
    ("Adobe Systems Software Ireland Ltd", "4-6 Riverwalk, Citywest, Dublin 24, Ireland", "Software & IT", "Marketing", "D", ["Adobe Creative Cloud All Apps", "Adobe Acrobat Pro licence"], (180, 650), "text"),
    ("e-conomic international A/S", "Langebrogade 1, 1411 København K", "Software & IT", "Other", "B", ["e-conomic abonnement {month}", "e-conomic tilkøb lønmodul"], (400, 1100), "text"),
    ("DSB", "Telegade 2, 2630 Taastrup", "Travel", "Travel", "C", ["Togbillet Odense - København", "Rejsekort optankning"], (120, 650), "scan"),
    ("SAS Scandinavian Airlines", "Frösundaviks allé 1, Stockholm", "Travel", "Travel", "B", ["Flybillet KØB - OSL tur/retur", "Flybillet KØB - ARN"], (900, 4800), "text"),
    ("Taxa 4x35", "Englandsvej 290, 2770 Kastrup", "Travel", "Other", "C", ["Taxikørsel", "Taxi lufthavn"], (90, 480), "photo"),
    ("Hotel Scandic Aarhus City", "Østergade 10, 8000 Aarhus C", "Travel", MEALS, "A", ["Overnatning 1 nat enkeltværelse", "Hotelværelse inkl. morgenmad"], (950, 2600), "text"),
    ("Restaurant Kok & Vin", "Brandts Passage 5, 5000 Odense C", MEALS, "Travel", "C", ["Kundemiddag 4 couverts", "Frokost forretningsmøde"], (280, 2900), "photo"),
    ("Lyreco Danmark A/S", "Industrivej 3, 2605 Brøndby", "Office supplies", "Office supplies", "A", ["Kopipapir A4 5 pakker", "Kuglepenne og blokke"], (140, 1800), "text"),
    ("Netto", "Kongensgade 40, 5000 Odense C", "Office supplies", MEALS, "C", ["Kaffe til kontoret", "Mælk og kaffefiltre"], (80, 420), "photo"),
    ("IKEA Odense", "Ørbækvej 91, 5220 Odense SØ", "Office supplies", "Other", "B", ["Kontorstol MARKUS", "Reol BILLY til kontor"], (400, 3200), "scan"),
    ("Meta Platforms Ireland Ltd", "4 Grand Canal Square, Dublin 2, Ireland", "Marketing", "Marketing", "D", ["Facebook ads campaign", "Instagram ads campaign"], (500, 6000), "text"),
    ("Google Ireland Limited", "Gordon House, Barrow Street, Dublin 4, Ireland", "Marketing", "Software & IT", "D", ["Google Ads campaign", "Google Ads search campaign"], (700, 7500), "text"),
    ("LinkedIn Ireland Unlimited", "Wilton Plaza, Dublin 2, Ireland", "Marketing", "Marketing", "D", ["LinkedIn sponsored content ads", "LinkedIn ads campaign"], (300, 4000), "text"),
    ("TDC Erhverv", "Teglholmsgade 1, 0900 København C", "Phone & internet", "Other", "A", ["Mobilabonnement erhverv {month}", "Fiber internet 1000/1000 {month}"], (199, 1200), "text"),
    ("Tryg Forsikring A/S", "Klausdalsbrovej 601, 2750 Ballerup", "Other", "Other", "B", ["Erhvervsforsikring kvartal", "Bankgebyr og forsikring"], (25, 2400), "scan"),
    ("Wolt", "Wolt Enterprises Oy, Helsinki", MEALS, "Other", "C", ["Madlevering kundemøde", "Frokost levering møde"], (150, 1400), "photo"),
    ("Zoom Video Communications Inc", "55 Almaden Blvd, San Jose, CA, USA", "Software & IT", "Phone & internet", "D", ["Zoom Pro video licence", "Zoom webinar licence"], (120, 900), "text"),
    ("Q-Park Danmark", "Englandsgade 25, 5000 Odense C", "Travel", "Other", "C", ["Parkering 3 timer", "Parkering kundebesøg"], (30, 250), "photo"),
    ("Mailchimp (Intuit Inc)", "405 N Angier Ave, Atlanta, GA, USA", "Marketing", "Software & IT", "D", ["Mailchimp Standard newsletter plan", "Mailchimp email campaign"], (90, 900), "text"),
]
NEW = {18, 19, 20, 21}
MONTH_DA = ["januar", "februar", "marts", "april", "maj", "juni", "juli"]
MONTH_EN = ["January", "February", "March", "April", "May", "June", "July"]
SIZE = [12, 12, 14, 16, 16, 18]

# ---------- number and date formats ----------
def da(v):  # 1.234,56
    s = f"{v:,.2f}"; return s.replace(",", "X").replace(".", ",").replace("X", ".")
def en(v):  # 1,234.56
    return f"{v:,.2f}"

# ---------- drawing: a layout returns a list of operations on a 595 x 842 point page ----------
def op_text(x, y, s, size=10, bold=False, align="left", mono=False): return ("t", x, y, s, size, bold, align, mono)
def op_line(x1, y1, x2, y2, w=0.8): return ("l", x1, y1, x2, y2, w)
def op_box(x, y, w, h, fill): return ("b", x, y, w, h, fill)

def layout(inv):
    s, L = inv["sup"], []
    net, vat, total, items = inv["net"], inv["vat"], inv["total"], inv["items"]
    d, m = inv["day"], inv["month"]
    if s["layout"] == "A":       # Danish standard invoice
        L += [op_box(40, 40, 230, 60, "#e8eef5"), op_text(52, 66, s["name"], 15, True), op_text(52, 84, s["addr"], 9)]
        L += [op_text(555, 60, "FAKTURA", 20, True, "right"), op_text(555, 84, f"Fakturanr.: {inv['no']}", 9, align="right"),
              op_text(555, 98, f"Fakturadato: {d:02d}.{m + 1:02d}.2026", 9, align="right"), op_text(555, 112, f"Forfaldsdato: {min(d + 14, 28):02d}.{m + 2:02d}.2026", 9, align="right")]
        L += [op_text(40, 150, "Faktureres til:", 9, True), op_text(40, 164, "Little Lab ApS, Kongensgade 1, 5000 Odense C", 9)]
        L += [op_line(40, 200, 555, 200), op_text(40, 214, "Beskrivelse", 9, True), op_text(400, 214, "Antal", 9, True, "right"), op_text(555, 214, "Beløb", 9, True, "right"), op_line(40, 222, 555, 222)]
        for i, (txt, amt) in enumerate(items):
            L += [op_text(40, 240 + i * 18, txt, 10), op_text(400, 240 + i * 18, "1", 10, align="right"), op_text(555, 240 + i * 18, da(amt), 10, align="right")]
        y = 260 + len(items) * 18
        L += [op_line(330, y, 555, y), op_text(450, y + 16, "Subtotal", 10, align="right"), op_text(555, y + 16, da(net), 10, align="right"),
              op_text(450, y + 32, "Moms 25%", 10, align="right"), op_text(555, y + 32, da(vat), 10, align="right"),
              op_text(450, y + 52, "I alt DKK", 12, True, "right"), op_text(555, y + 52, da(total), 12, True, "right")]
        L += [op_line(40, 780, 555, 780), op_text(40, 796, f"Bank: reg. 1234 konto 0012345678  ·  CVR {inv['cvr']}", 8)]
    elif s["layout"] == "B":     # Danish modern, amount due in a box, date in words
        L += [op_text(297, 70, s["name"], 20, True, "center"), op_text(297, 90, s["addr"], 9, align="center"), op_line(150, 104, 445, 104)]
        L += [op_text(40, 150, f"Faktura {inv['no']}", 13, True), op_text(40, 168, f"Dato: {d}. {MONTH_DA[m]} 2026", 10), op_text(40, 184, "Kunde: Little Lab ApS, Odense", 10)]
        for i, (txt, amt) in enumerate(items):
            L += [op_text(40, 230 + i * 22, txt, 11), op_text(555, 230 + i * 22, f"kr. {da(amt)}", 11, align="right")]
        y = 250 + len(items) * 22
        L += [op_box(300, y, 255, 54, "#f1e8cf"), op_text(312, y + 22, "Beløb at betale", 12, True), op_text(545, y + 22, f"kr. {da(total)}", 13, True, "right"),
              op_text(312, y + 42, f"heraf moms {da(vat)}", 9)]
        L += [op_text(297, 800, f"CVR {inv['cvr']}  ·  Betales senest 14 dage efter fakturadato", 8, align="center")]
    elif s["layout"] == "C":     # till receipt, narrow and monospaced
        x0, x1 = 190, 405
        L += [op_text(297, 70, s["name"].upper(), 13, True, "center", True), op_text(297, 86, s["addr"], 8, align="center", mono=True),
              op_text(297, 100, f"CVR {inv['cvr']}", 8, align="center", mono=True), op_text(x0, 128, f"{d:02d}-{m + 1:02d}-2026  {inv['time']}", 9, mono=True),
              op_text(x1, 128, f"Kvit. {inv['no'][-4:]}", 9, align="right", mono=True), op_line(x0, 138, x1, 138, 0.5)]
        for i, (txt, amt) in enumerate(items):
            L += [op_text(x0, 156 + i * 16, txt, 9, mono=True), op_text(x1, 156 + i * 16, da(amt), 9, align="right", mono=True)]
        y = 170 + len(items) * 16
        L += [op_line(x0, y, x1, y, 0.5), op_text(x0, y + 18, "TOTAL DKK", 11, True, mono=True), op_text(x1, y + 18, da(total), 11, True, "right", True),
              op_text(x0, y + 36, "Moms udgør", 9, mono=True), op_text(x1, y + 36, da(vat), 9, align="right", mono=True),
              op_text(x0, y + 54, "Betalt med kort ****4821", 9, mono=True), op_text(297, y + 84, "TAK FOR BESØGET", 9, align="center", mono=True)]
    else:                        # D: foreign supplier, English, US number format, reverse charge
        L += [op_text(40, 64, s["name"], 15, True), op_text(40, 80, s["addr"], 8), op_text(555, 64, "INVOICE", 22, True, "right")]
        L += [op_text(40, 130, "Bill to", 9, True), op_text(40, 144, "Little Lab ApS, Kongensgade 1, 5000 Odense C, Denmark", 9), op_text(40, 158, "VAT no. DK12345678", 9)]
        L += [op_text(380, 130, "Invoice number", 9, True), op_text(555, 130, inv["no"], 9, align="right"),
              op_text(380, 144, "Invoice date", 9, True), op_text(555, 144, f"{MONTH_EN[m]} {d}, 2026", 9, align="right")]
        L += [op_box(40, 190, 515, 20, "#1f2b3a"), op_text(48, 204, "Description", 9, True), op_text(547, 204, "Amount (DKK)", 9, True, "right")]
        for i, (txt, amt) in enumerate(items):
            L += [op_text(48, 228 + i * 18, txt, 10), op_text(547, 228 + i * 18, en(amt), 10, align="right")]
        y = 250 + len(items) * 18
        L += [op_text(440, y, "Subtotal", 10, align="right"), op_text(547, y, en(total), 10, align="right"),
              op_text(440, y + 16, "VAT 0% (reverse charge)", 9, align="right"), op_text(547, y + 16, "0.00", 10, align="right"),
              op_line(330, y + 24, 555, y + 24), op_text(440, y + 42, "Total amount due", 12, True, "right"), op_text(547, y + 42, f"DKK {en(total)}", 12, True, "right")]
        L += [op_text(40, 790, "Reverse charge: VAT to be accounted for by the recipient.", 8)]
    return L

def write_pdf(ops, path):
    c = canvas.Canvas(str(path), pagesize=A4)
    W, H = A4
    for o in ops:
        if o[0] == "t":
            _, x, y, s, size, bold, align, mono = o
            c.setFont(("Courier-Bold" if bold else "Courier") if mono else ("Helvetica-Bold" if bold else "Helvetica"), size)
            fn = {"left": c.drawString, "right": c.drawRightString, "center": c.drawCentredString}[align]
            c.setFillColorRGB(.1, .1, .1); fn(x, H - y, s)
        elif o[0] == "l":
            _, x1, y1, x2, y2, w = o; c.setLineWidth(w); c.line(x1, H - y1, x2, H - y2)
        else:
            _, x, y, w, h, fill = o
            col = tuple(int(fill[i:i + 2], 16) / 255 for i in (1, 3, 5))
            c.setFillColorRGB(*col); c.rect(x, H - y - h, w, h, stroke=0, fill=1)
            if fill == "#1f2b3a": pass
    c.save()

def render_image(ops, scale=2.1):
    img = Image.new("RGB", (int(595 * scale), int(842 * scale)), "white")
    d = ImageDraw.Draw(img)
    font = lambda size, bold, mono: ImageFont.truetype(str(FONTS / (("consolab.ttf" if bold else "consola.ttf") if mono else ("arialbd.ttf" if bold else "arial.ttf"))), int(size * scale))
    for o in ops:
        if o[0] == "b":
            _, x, y, w, h, fill = o; d.rectangle([x * scale, y * scale, (x + w) * scale, (y + h) * scale], fill=fill)
    for o in ops:
        if o[0] == "t":
            _, x, y, s, size, bold, align, mono = o
            f = font(size, bold, mono); w = d.textlength(s, font=f)
            xx = x * scale - (w if align == "right" else w / 2 if align == "center" else 0)
            d.text((xx, y * scale - size * scale * .85), s, font=f, fill="#151515")
        elif o[0] == "l":
            _, x1, y1, x2, y2, w = o; d.line([x1 * scale, y1 * scale, x2 * scale, y2 * scale], fill="#222", width=max(1, int(w * scale)))
    return img

def scanned(img, strength):
    """Make a clean render look scanned or photographed: grey paper, slight rotation, blur and noise."""
    g = img.convert("L")
    angle = rng.uniform(-1.4, 1.4) * strength
    g = g.rotate(angle, resample=Image.BICUBIC, expand=False, fillcolor=235)
    g = g.filter(ImageFilter.GaussianBlur(0.6 * strength))
    px = g.load(); W, H = g.size
    for _ in range(int(W * H * 0.01 * strength)):                     # speckle noise
        x, y = rng.randrange(W), rng.randrange(H); px[x, y] = rng.choice((40, 90, 200))
    g = g.point(lambda v: int(30 + v * 0.82))                           # grey paper, less contrast
    if strength > 1:                                                     # photos: uneven light
        shade = Image.linear_gradient("L").resize(g.size).point(lambda v: int(v * 0.25))
        g = Image.composite(g.point(lambda v: max(0, v - 35)), g, shade)
    return g.convert("RGB")

def invoice(mi, month, day):
    name, addr, acc, bo, lay, texts, (lo, hi), kind = SUPPLIERS[mi]
    total = round(lo + rng.random() * (hi - lo), 2)
    vat = 0.0 if lay == "D" else round(total * 0.2, 2)
    net = round(total - vat, 2)
    descs = [t.format(month=MONTH_DA[month]) for t in rng.sample(texts, 1 if rng.random() < .6 else 2)]
    split = [net] if len(descs) == 1 else [round(net * .7, 2), round(net - round(net * .7, 2), 2)]
    items = list(zip(descs, split if lay != "D" else ([total] if len(descs) == 1 else [round(total * .7, 2), round(total - round(total * .7, 2), 2)])))
    return {"sup": {"name": name, "addr": addr, "layout": lay}, "acc": acc, "bo": bo, "kind": kind, "isNew": mi in NEW, "mi": mi,
            "net": net, "vat": vat, "total": total, "items": items, "day": day, "month": month,
            "no": f"{2026}{month + 1:02d}{rng.randrange(1000, 9999)}", "cvr": f"{rng.randrange(10000000, 99999999)}", "time": f"{rng.randrange(9, 20):02d}:{rng.randrange(60):02d}"}

def save(inv, idx):
    ops = layout(inv)
    kind = inv["kind"]
    if kind == "text" and rng.random() < .12: kind = "scan"                # a few text suppliers send scanned copies
    stem = f"{inv['month'] + 1:02d}-{idx:02d}"
    if kind == "text":
        file = f"{stem}.pdf"; write_pdf(ops, OUT / file)
    elif kind == "scan":
        file = f"{stem}.pdf"; img = scanned(render_image(ops), 1.0)
        img.save(OUT / file, "PDF", resolution=150)
    else:
        file = f"{stem}.jpg"; img = scanned(render_image(ops), 1.6)
        # crop to the receipt, as a phone photo would
        img = img.crop((int(150 * 2.1), int(40 * 2.1), int(445 * 2.1), int(min(842, 300 + len(inv["items"]) * 16) * 2.1)))
        img.save(OUT / file, "JPEG", quality=70)
    words = " ".join([inv["sup"]["name"]] + [t for t, _ in inv["items"]])
    return {"file": file, "kind": kind, "layout": inv["sup"]["layout"], "acc": inv["acc"], "bo": inv["bo"], "isNew": inv["isNew"],
            "supplier": inv["sup"]["name"], "text": words, "total": inv["total"], "vat": inv["vat"],
            "date": f"2026-{inv['month'] + 1:02d}-{inv['day']:02d}"}

for old in OUT.glob("*"):
    old.unlink()
months = []
for month, n in enumerate(SIZE):
    pool = 18 if month < 3 else 22
    order = [0] + ([1, 7, 9, 10, 13, 16, 11, 17, 5, 14, 3] if month == 0 else [18, 19, 20, 21] if month == 3 else [])
    while len(order) < n:
        mi = 1 + rng.randrange(pool - 1)
        if month >= 3 and rng.random() < .3: mi = 18 + rng.randrange(4)
        order.append(mi)
    months.append([save(invoice(mi, month, min(1 + i * 2, 28)), i + 1) for i, mi in enumerate(order)])
test = []
for i in range(len(SUPPLIERS) * 2):
    inv = invoice(i % len(SUPPLIERS), 6, 1 + (i % 28))
    test.append({"acc": inv["acc"], "text": " ".join([inv["sup"]["name"]] + [t for t, _ in inv["items"]]), "total": inv["total"]})
(OUT / "manifest.json").write_text(json.dumps({"months": months, "test": test}, ensure_ascii=False, indent=1), encoding="utf-8")
kinds = {}
for m in months:
    for x in m: kinds[x["kind"]] = kinds.get(x["kind"], 0) + 1
print("invoices:", sum(len(m) for m in months), kinds, "files in", OUT)
