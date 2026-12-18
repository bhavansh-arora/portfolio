"""Free downloads for the blog (run by hand: python3 tools/freebies.py).

Writes into public/downloads/ and public/assets/img/blog/:
  website-brief-template.docx  editable copy (opens in Word, Google Docs and Pages)
  website-brief-template.pdf   printable copy with writing space
  website-brief-example-*.webp image of a filled-in example brief (fictional business, labelled as an example)
Needs python-docx, reportlab, pypdfium2 and Pillow.
"""
import io
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "..", "public")
DL = os.path.join(OUT, "downloads")
IMG = os.path.join(OUT, "assets", "img", "blog")

SITE = "web.codebunny.net"
PREVIEW = "https://web.codebunny.net/free-website-preview/?ref=brief-template"

NAVY, GOLD, PAPER, INK, DIM = (0x0B, 0x16, 0x28), (0xC9, 0x9E, 0x54), (0xF6, 0xF1, 0xE6), (0x10, 0x1B, 0x2D), (0x56, 0x60, 0x76)

INTRO = ("Answer in plain language. One or two pages is plenty. Skip anything you don't know yet: "
         "a good designer will ask. Send the same brief to every designer you talk to, so the quotes compare like for like.")

SECTIONS = [
    ("About your business", [
        "Business name and what you do, in one or two sentences",
        "How long you've been running",
        "Where you work (town, region, country, or online only)",
        "What makes you different from competitors"]),
    ("Your customers", [
        "Who is your ideal customer, and what are they struggling with?",
        "How do they find you today?",
        "What do they ask before they buy?",
        "What might stop them choosing you?"]),
    ("The one goal for the website", [
        "Pick one: more enquiries, more bookings, online sales, looking more credible, or ranking on Google",
        "Add a number if you can, for example \"5 enquiries a month now, 15 wanted\""]),
    ("Your current website", [
        "Address (URL), if you have one",
        "What you like about it",
        "What frustrates you or your customers",
        "Who built it, and what platform it's on"]),
    ("Pages and features", [
        "Pages you know you need",
        "Features: booking, payments, quote form, calculator, blog, gallery, members area",
        "Tools it must connect to: calendar, CRM, email marketing, payments",
        "Mark each one: must have at launch, or later"]),
    ("Look and feel", [
        "Three websites you like, and what you like about each",
        "One you dislike, and why",
        "Brand assets you already have: logo, colours, fonts, photos",
        "Three words visitors should feel"]),
    ("Content", [
        "Who writes the words: you, the designer, or both?",
        "Photos and videos you have",
        "Reviews and testimonials you can use"]),
    ("Practicalities", [
        "Budget range",
        "Ideal launch date and any fixed deadline",
        "Who makes the final decision",
        "Who will update the site after launch"]),
]

# Fictional example business, shown as an example only.
EXAMPLE = [
    ("Business", "Rowan & Co, a two-person mortgage broker in Leeds, trading for 6 years."),
    ("Customers", "First-time buyers aged 25 to 40 who feel overwhelmed and compare three or four brokers."),
    ("Goal", "Go from 8 to 20 enquiries a month."),
    ("Current site", "Five years old, slow on phones, no reviews shown. Built on WordPress by a friend."),
    ("Pages", "Home, about, first-time buyers, remortgage, self-employed, reviews, contact."),
    ("Features", "Mortgage calculator and callback form at launch. Google reviews feed later."),
    ("Look and feel", "Trustworthy and warm, not corporate. Likes a clear menu and big phone number."),
    ("Content", "Needs help with the words. Has 180 Google reviews and team photos."),
    ("Budget", "GBP 3,000 to 5,000."),
    ("Launch", "Before spring. Final say: both partners."),
]

NEXT = ("Next step: send us your brief and we'll design your new homepage on a live link, free, "
        "within 3 to 5 business days. No card, no contract.")


# ------------------------------------------------------------------ Word copy
def build_docx(path):
    from docx import Document
    from docx.shared import Pt, RGBColor, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    d = Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(2.2)
        s.top_margin = s.bottom_margin = Cm(2)
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    h = d.add_heading("Website brief", 0)
    for r in h.runs: r.font.color.rgb = RGBColor(*NAVY)
    p = d.add_paragraph(); r = p.add_run("Free template from Code Bunny  |  " + SITE); r.font.color.rgb = RGBColor(*DIM); r.font.size = Pt(9)
    d.add_paragraph(INTRO)
    for i, (title, qs) in enumerate(SECTIONS, 1):
        hh = d.add_heading(f"{i}. {title}", level=1)
        for r in hh.runs: r.font.color.rgb = RGBColor(*NAVY)
        for q in qs:
            qp = d.add_paragraph(style="List Bullet"); qr = qp.add_run(q); qr.bold = True; qr.font.size = Pt(10.5)
            ap = d.add_paragraph("Your answer: "); ap.paragraph_format.left_indent = Cm(0.63)
            ap.runs[0].font.color.rgb = RGBColor(*DIM)
    d.add_page_break()
    hh = d.add_heading("Example: a filled-in brief", level=1)
    for r in hh.runs: r.font.color.rgb = RGBColor(*NAVY)
    d.add_paragraph("A made-up business, to show the level of detail that helps a designer quote.").runs[0].italic = True
    for k, v in EXAMPLE:
        p = d.add_paragraph(); r = p.add_run(k + ": "); r.bold = True; p.add_run(v)
    d.add_paragraph()
    p = d.add_paragraph(); r = p.add_run(NEXT); r.bold = True
    p = d.add_paragraph(); r = p.add_run(PREVIEW); r.font.color.rgb = RGBColor(*GOLD)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    d.core_properties.title = "Website brief template"
    d.core_properties.author = "Code Bunny"
    d.save(path)


# ------------------------------------------------------------------ PDF copy
def _rl():
    from reportlab.lib.colors import Color
    c = lambda t: Color(t[0] / 255, t[1] / 255, t[2] / 255)
    return c(NAVY), c(GOLD), c(PAPER), c(INK), c(DIM)


def _wrap(cv, text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cv.stringWidth(t, font, size) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def build_pdf(path):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    navy, gold, paper, ink, dim = _rl()
    W, H = A4
    M = 48
    cv = canvas.Canvas(path, pagesize=A4)
    cv.setTitle("Website brief template"); cv.setAuthor("Code Bunny")

    def header(first=False):
        cv.setFillColor(navy); cv.rect(0, H - (96 if first else 36), W, 96 if first else 36, stroke=0, fill=1)
        cv.setFillColor(gold); cv.setFont("Helvetica-Bold", 8)
        cv.drawString(M, H - 22, "CODE BUNNY  ·  FREE WEBSITE BRIEF TEMPLATE")
        cv.drawRightString(W - M, H - 22, SITE)
        if first:
            cv.setFillColor(paper); cv.setFont("Times-Roman", 30); cv.drawString(M, H - 66, "Website brief")
        cv.setFillColor(dim); cv.setFont("Helvetica", 7.5)
        cv.drawCentredString(W / 2, 22, f"Page {cv.getPageNumber()}  ·  Get a free homepage preview: {SITE}/free-website-preview/")

    header(True)
    y = H - 120
    cv.setFillColor(ink); cv.setFont("Helvetica", 10)
    for ln in _wrap(cv, INTRO, "Helvetica", 10, W - 2 * M):
        cv.drawString(M, y, ln); y -= 14
    y -= 8
    for i, (title, qs) in enumerate(SECTIONS, 1):
        need = 30 + len(qs) * 46
        if y - need < 50:
            cv.showPage(); header(); y = H - 66
        cv.setFillColor(gold); cv.setFont("Helvetica-Bold", 9); cv.drawString(M, y, f"{i:02d}")
        cv.setFillColor(navy); cv.setFont("Times-Bold", 15); cv.drawString(M + 22, y - 1, title)
        y -= 22
        for q in qs:
            cv.setFillColor(ink); cv.setFont("Helvetica-Bold", 9.5)
            for ln in _wrap(cv, q, "Helvetica-Bold", 9.5, W - 2 * M - 22):
                cv.drawString(M + 22, y, ln); y -= 12
            cv.setStrokeColor(dim); cv.setLineWidth(0.4)
            for _ in range(2):
                y -= 14; cv.line(M + 22, y, W - M, y)
            y -= 12
        y -= 6
    # example + next step page
    cv.showPage(); header(); y = H - 70
    y = draw_example(cv, M, y, W - 2 * M, navy, gold, ink, dim)
    y -= 26
    cv.setFillColor(navy); cv.roundRect(M, y - 70, W - 2 * M, 70, 8, stroke=0, fill=1)
    cv.setFillColor(paper); cv.setFont("Helvetica-Bold", 10.5)
    yy = y - 22
    for ln in _wrap(cv, NEXT, "Helvetica-Bold", 10.5, W - 2 * M - 36):
        cv.drawString(M + 18, yy, ln); yy -= 14
    cv.setFillColor(gold); cv.setFont("Helvetica", 9.5); cv.drawString(M + 18, yy - 2, PREVIEW)
    cv.linkURL(PREVIEW, (M, y - 70, W - M, y), relative=0)
    cv.save()


def draw_example(cv, x, y, w, navy, gold, ink, dim):
    cv.setFillColor(gold); cv.setFont("Helvetica-Bold", 8.5); cv.drawString(x, y, "EXAMPLE  ·  A MADE-UP BUSINESS")
    y -= 24
    cv.setFillColor(navy); cv.setFont("Times-Roman", 22); cv.drawString(x, y, "A filled-in website brief")
    y -= 26
    for k, v in EXAMPLE:
        cv.setFillColor(navy); cv.setFont("Helvetica-Bold", 9.5); cv.drawString(x, y, k)
        cv.setFillColor(ink); cv.setFont("Helvetica", 9.5)
        lines = _wrap(cv, v, "Helvetica", 9.5, w - 110)
        for ln in lines:
            cv.drawString(x + 110, y, ln); y -= 13
        y -= 7
        cv.setStrokeColor(dim); cv.setLineWidth(0.3); cv.line(x, y + 3, x + w, y + 3); y -= 8
    cv.setFillColor(dim); cv.setFont("Helvetica-Oblique", 9)
    cv.drawString(x, y - 4, "Under 120 words, and a designer can quote and start from it.")
    return y - 10


def build_example_image():
    """A4-proportioned card with the filled-in example, rendered to WebP for the article."""
    from reportlab.pdfgen import canvas
    import pypdfium2 as pdfium
    navy, gold, paper, ink, dim = _rl()
    W, H = 560, 430
    buf = io.BytesIO()
    cv = canvas.Canvas(buf, pagesize=(W, H))
    cv.setFillColor(paper); cv.rect(0, 0, W, H, stroke=0, fill=1)
    cv.setFillColor(navy); cv.rect(0, H - 30, W, 30, stroke=0, fill=1)
    cv.setFillColor(gold); cv.setFont("Helvetica-Bold", 7.5); cv.drawString(32, H - 19, "WEBSITE BRIEF  ·  EXAMPLE")
    cv.drawRightString(W - 32, H - 19, "Code Bunny template")
    draw_example(cv, 32, H - 62, W - 64, navy, gold, ink, dim)
    cv.save()
    pdf = pdfium.PdfDocument(buf.getvalue())
    img = pdf[0].render(scale=1200 / W).to_pil().convert("RGB")
    paths = []
    for wpx in (1200, 640):
        im = img.resize((wpx, round(img.height * wpx / img.width)))
        p = os.path.join(IMG, f"website-brief-example-{wpx}.webp")
        im.save(p, "WEBP", quality=86); paths.append((p, im.size))
    return paths


if __name__ == "__main__":
    os.makedirs(DL, exist_ok=True)
    build_docx(os.path.join(DL, "website-brief-template.docx"))
    build_pdf(os.path.join(DL, "website-brief-template.pdf"))
    for p, size in build_example_image():
        print(p, size)
    print("downloads:", sorted(os.listdir(DL)))
