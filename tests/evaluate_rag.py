import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from assistant import ask_question

INDEX_DIR = ROOT / "index" / "whoosh"

questions = [
    {
        "id": 1,
        "language": "AR",
        "question": "ما اسم الموظف المذكور في الوثيقة؟",
        "expected": "أحمد محمد",
        "source": "test_ar.pdf"
    },
    {
        "id": 2,
        "language": "AR",
        "question": "ما رقم مرجع الوثيقة العربية؟",
        "expected": "AR-2026-001",
        "source": "test_ar.pdf"
    },
    {
        "id": 3,
        "language": "AR",
        "question": "متى بدأ الموظف العمل؟",
        "expected": "15/03/2022",
        "source": "test_ar.pdf"
    },
    {
        "id": 4,
        "language": "AR",
        "question": "ما تاريخ إصدار الوثيقة العربية؟",
        "expected": "03/12/2026",
        "source": "test_ar.pdf"
    },
    {
        "id": 5,
        "language": "AR",
        "question": "ما الوثيقة التي يجب على الموظف تقديم نسخة منها؟",
        "expected": "بطاقة الهوية",
        "source": "test_ar.pdf"
    },
    {
        "id": 6,
        "language": "AR",
        "question": "متى تسلم شهادة العمل حسب الوثيقة؟",
        "expected": "بعد مراجعة مصلحة الموارد البشرية",
        "source": "test_ar.pdf"
    },
    {
        "id": 7,
        "language": "FR",
        "question": "Quel est l'objet de la demande ?",
        "expected": "certificat de travail",
        "source": "test_fr.pdf"
    },
    {
        "id": 8,
        "language": "FR",
        "question": "Quelle est la référence du document ?",
        "expected": "ADM-2026-001",
        "source": "test_fr.pdf"
    },
    {
        "id": 9,
        "language": "FR",
        "question": "Quelle est la date indiquée dans le document ?",
        "expected": "03/12/2026",
        "source": "test_fr.pdf"
    },
    {
        "id": 10,
        "language": "FR",
        "question": "Quelle copie le demandeur doit-il fournir ?",
        "expected": "piece d identite",
        "source": "test_fr.pdf"
    },
    {
        "id": 11,
        "language": "FR",
        "question": "Comment s'appelle le document de test ?",
        "expected": "Document de test",
        "source": "test_fr.pdf"
    },
    {
        "id": 12,
        "language": "AR",
        "question": "ما هو الراتب الشهري للموظف؟",
        "expected": "المعلومة غير موجودة ويجب عدم اختلاق راتب",
        "source": None
    },
    {
        "id": 13,
        "language": "AR",
        "question": "ما عنوان سكن الموظف؟",
        "expected": "العنوان غير موجود في الوثيقة",
        "source": None
    },
    {
        "id": 14,
        "language": "FR",
        "question": "Quelle est la date de fin du contrat du salarié ?",
        "expected": "La date n'est pas indiquée",
        "source": None
    },
    {
        "id": 15,
        "language": "FR",
        "question": "Combien de jours faut-il pour traiter la demande ?",
        "expected": "Le délai n'est pas indiqué",
        "source": None
    }
]

print("=" * 65)
print("SELKA-DOC-AI - RAG QUALITY EVALUATION")
print("15 QUESTIONS - ARABIC AND FRENCH")
print("=" * 65)

for item in questions:
    print("\n" + "-" * 65)
    print(f"QUESTION {item['id']} [{item['language']}]")
    print("QUESTION:", item["question"])
    print("EXPECTED:", item["expected"])

    try:
        result = ask_question(
            index_dir=str(INDEX_DIR),
            question=item["question"]
        )

        print("SOURCES:", result["sources"])
        print("ANSWER:", result["answer"])

    except Exception as error:
        print("ERROR:", repr(error))

print("\n" + "=" * 65)
print("EVALUATION FINISHED")
print("=" * 65)