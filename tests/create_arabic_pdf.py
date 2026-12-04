
from pathlib import Path

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4

import arabic_reshaper
from bidi.algorithm import get_display


# Project paths

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT = DATA_DIR / "test_ar.pdf"


# Page configuration

PAGE_WIDTH, PAGE_HEIGHT = A4

FONT_PATH = Path(r"C:\Windows\Fonts\arial.ttf")

if not FONT_PATH.exists():
    raise FileNotFoundError(
        f"Arabic font not found: {FONT_PATH}"
    )


# Register Arabic font

pdfmetrics.registerFont(
    TTFont("ArabicFont", str(FONT_PATH))
)


# Original Arabic document text

lines = [
    "طلب شهادة عمل",
    "رقم المرجع: AR-2026-001",
    "اسم الموظف: أحمد محمد",
    "تاريخ التوظيف: 15/03/2022",
    "تاريخ إصدار الوثيقة: 03/12/2026",
    "يجب على الموظف تقديم نسخة من بطاقة الهوية.",
    "تُسلّم شهادة العمل بعد مراجعة مصلحة الموارد البشرية."
]


# Create PDF

c = canvas.Canvas(
    str(OUTPUT),
    pagesize=A4
)

c.setTitle("SELKA-DOC-AI Arabic Test Document")

c.setFont("ArabicFont", 12)

# Draw a right-aligned title.

title = get_display(
    arabic_reshaper.reshape("طلب شهادة عمل")
)

c.setFont("ArabicFont", 18)

c.drawRightString(
    PAGE_WIDTH - 40,
    PAGE_HEIGHT - 65,
    title
)


# Draw the document lines.

c.setFont("ArabicFont", 12)

y = PAGE_HEIGHT - 125

for line in lines[1:]:

    reshaped_text = arabic_reshaper.reshape(line)
    display_text = get_display(reshaped_text)

    c.drawRightString(
        PAGE_WIDTH - 40,
        y,
        display_text
    )

    y -= 48


c.save()

print("ARABIC PDF CREATED:", OUTPUT)
print("PAGE SIZE: A4")
print("ARABIC SHAPING: ENABLED")
print("RIGHT-TO-LEFT DISPLAY: ENABLED")
print("RESULT: PASS")
