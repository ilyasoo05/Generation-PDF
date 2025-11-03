from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase.pdfmetrics import stringWidth
from io import BytesIO
import os
from PIL import Image as PILImage

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "static", "images", "logo.jpg")  

def create_aligned_paragraphs(title, counts, styles):
    items = list(counts.items())
    paras = []
    if not items:
        return paras
    first_item_text = f"{items[0][0]} ({items[0][1]})"
    paras.append(Paragraph(f"<b>{title}</b> {first_item_text}", styles["Normal"]))
    title_width = stringWidth(title, styles["Normal"].fontName, styles["Normal"].fontSize) + 7
    for k, v in items[1:]:
        paras.append(Paragraph(f"{k} ({v})", ParagraphStyle(name=f"Indented_{title}", parent=styles["Normal"], leftIndent=title_width)))
    return paras

def generate_pdf(summary: dict, excel_filename: str) -> BytesIO:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    styles = getSampleStyleSheet()
    styles["Title"].fontSize = 25
    styles["Title"].spaceAfter = 20
    styles.add(ParagraphStyle(name="Subtitle", fontSize=18, alignment=1, spaceAfter=20))
    
    story = []

    if os.path.exists(LOGO_PATH):
        pil_img = PILImage.open(LOGO_PATH)
        ratio = pil_img.height / pil_img.width
        width = 200
        height = width * ratio
        logo = RLImage(LOGO_PATH, width=width, height=height)
        logo.hAlign = 'CENTER'
        story.append(logo)
        story.append(Spacer(1, 15))

    story.append(Paragraph(f"<b>RAPPORT \"{excel_filename}\"</b>", styles["Title"]))

    date_range = ""
    for col in summary.get("columns", []):
        if col["type"] == "dates":
            date_range = col["result"]["range_text"]
            break
    if date_range:
        story.append(Paragraph(f"<i>{date_range}</i>", styles["Subtitle"]))

    story.append(Spacer(1, 20))

    for col in summary.get("columns", []):
        if col["type"] == "numbers":
            story.append(Paragraph(f"<b>{col['name']} :</b> {col['result']['sum']}", styles["Normal"]))
            story.append(Spacer(1, 5))

    for col in summary.get("columns", []):
        if col["type"] == "texts":
            counts = {v['value']: v['count'] for v in col['result']['values']}
            story.extend(create_aligned_paragraphs(f"{col['name']} :", counts, styles))
            story.append(Spacer(1, 5))

    doc.build(story)
    buffer.seek(0)
    return buffer