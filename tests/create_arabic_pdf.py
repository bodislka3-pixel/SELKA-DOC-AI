from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path

output = Path(__file__).resolve().parents[1] / "data" / "test_ar.pdf"

pdfmetrics.registerFont(
    TTFont("ArabicFont", r"C:\Windows\Fonts\arial.ttf")
)

c = canvas.Canvas(str(output))
c.setFont("ArabicFont", 16)

lines = [
    "طلب شهادة عمل",
    "رقم المرجع: AR-2026-001",
    "اسم الموظف: أحمد محمد",
    "تاريخ التوظيف: 15/03/2022",
    "تاريخ إصدار الوثيقة: 03/12/2026",
    "يجب على الموظف تقديم نسخة من بطاقة الهوية.",
    "تُسلّم شهادة العمل بعد مراجعة مصلحة الموارد البشرية."
]

y = 800

for line in lines:
    c.drawRightString(550, y, line)
    y -= 45

c.save()

print("ARABIC PDF CREATED:", output)