
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from assistant import _is_relevant, _no_results_message


class TestAssistantRelevance(unittest.TestCase):

    def setUp(self):
        self.french_document = {
            "text": (
                "SELKA-DOC-AI - Document de test\n"
                "Reference: ADM-2026-001\n"
                "Objet: Demande de certificat de travail\n"
                "Le present document est un fichier de test.\n"
                "Le demandeur doit fournir une copie "
                "de sa piece d identite.\n"
                "Date: 03/12/2026"
            )
        }

        self.arabic_document = {
            "text": (
                "طلب شهادة عمل\n"
                "رقم المرجع: AR-2026-001\n"
                "اسم الموظف: أحمد محمد\n"
                "تاريخ التوظيف: 15/03/2022\n"
                "تاريخ إصدار الوثيقة: 03/12/2026\n"
                "يجب على الموظف تقديم نسخة من بطاقة الهوية."
            )
        }

    def test_french_reference_with_accent_difference(self):
        question = "Quelle est la référence du document ?"

        self.assertTrue(
            _is_relevant(question, self.french_document)
        )

    def test_french_date_question(self):
        question = (
            "Quelle est la date indiquée dans le document ?"
        )

        self.assertTrue(
            _is_relevant(question, self.french_document)
        )

    def test_french_contract_end_question_is_rejected(self):
        question = (
            "Quelle est la date de fin du contrat du salarié ?"
        )

        self.assertFalse(
            _is_relevant(question, self.french_document)
        )

    def test_french_processing_delay_is_rejected(self):
        question = (
            "Combien de jours faut-il pour traiter la demande ?"
        )

        self.assertFalse(
            _is_relevant(question, self.french_document)
        )

    def test_arabic_employee_question(self):
        question = "ما اسم الموظف المذكور في الوثيقة؟"

        self.assertTrue(
            _is_relevant(question, self.arabic_document)
        )

    def test_arabic_employment_question(self):
        question = "متى بدأ الموظف العمل؟"

        self.assertTrue(
            _is_relevant(question, self.arabic_document)
        )

    def test_arabic_missing_salary_has_no_relevant_chunk(self):
        question = "ما هو الراتب الشهري للموظف؟"

        self.assertFalse(
            _is_relevant(question, self.arabic_document)
        )

    def test_french_fallback_language(self):
        answer = _no_results_message(
            "Quelle est la date de fin du contrat ?"
        )

        self.assertIn("Aucun passage", answer)

    def test_arabic_fallback_language(self):
        answer = _no_results_message(
            "ما هو عنوان الموظف؟"
        )

        self.assertIn("لم أعثر", answer)


if __name__ == "__main__":
    unittest.main()
