
import re
import unicodedata

from search_engine import search_chunks
from llm import generate_answer


TOKEN_PATTERN = re.compile(
    r"[A-Za-zÀ-ÖØ-öø-ÿ]+|[\u0600-\u06FF]+|\d+"
)

RAW_STOP_WORDS = """
ما ماذا متى من في على الى إلى عن هل هو هي هم هن
الذي التي الذين اللاتي هذا هذه ذلك تلك هنا هناك
حسب منها منه بها به لها له كما ثم او أو و ف
quel quelle quels quelles est de du des la le les
un une dans au aux a à en et pour par sur
que qui ce cette ces son sa ses il elle ils elles
comment combien doit doivent faut s appelle
what is the a an in on at of for to from with
how many does do did was were are and or
"""

ARABIC_SYNONYMS = {
    "بدأ": "توظيف",
    "بدا": "توظيف",
    "بدء": "توظيف",
    "عمل": "توظيف",
    "توظيف": "توظيف",
}


def _normalize_token(token):
    """Normalize Arabic, French and English tokens."""

    token = unicodedata.normalize("NFKD", token.casefold())

    token = "".join(
        char
        for char in token
        if not unicodedata.combining(char)
    )

    token = token.replace("ـ", "")

    token = token.translate(
        str.maketrans({
            "أ": "ا",
            "إ": "ا",
            "آ": "ا",
            "ٱ": "ا",
            "ؤ": "و",
            "ئ": "ي",
            "ى": "ي",
        })
    )

    if token.startswith("ال") and len(token) > 4:
        token = token[2:]

    return ARABIC_SYNONYMS.get(token, token)


STOP_WORDS = {
    _normalize_token(word)
    for word in RAW_STOP_WORDS.split()
}


def _content_terms(text):
    """Return meaningful normalized words from text."""

    terms = set()

    for token in TOKEN_PATTERN.findall(str(text)):
        normalized = _normalize_token(token)

        if len(normalized) <= 1:
            continue

        if normalized in STOP_WORDS:
            continue

        terms.add(normalized)

    return terms


def _is_relevant(question, result):
    """Check whether a retrieved chunk is relevant to a question."""

    question_terms = _content_terms(question)

    if not question_terms:
        return True

    document_terms = _content_terms(result.get("text", ""))

    if not document_terms:
        return False

    matched_terms = question_terms.intersection(document_terms)

    required_matches = 1 if len(question_terms) == 1 else 2
    coverage = len(matched_terms) / len(question_terms)

    return (
        len(matched_terms) >= required_matches
        and coverage >= 0.5
    )


def _no_results_message(question):
    """Return a no-results message in the question language."""

    if re.search(r"[\u0600-\u06FF]", question):
        return (
            "لم أعثر على مقاطع ذات صلة كافية "
            "في الوثائق المفهرسة للإجابة عن سؤالك."
        )

    return (
        "Aucun passage suffisamment pertinent n'a été trouvé "
        "dans les documents indexés pour répondre à votre question."
    )


def ask_question(index_dir, question, limit=5):
    """Search indexed documents and generate a grounded answer."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    candidate_limit = max(limit * 3, 15)

    candidates = search_chunks(
        index_dir=index_dir,
        query=question,
        limit=candidate_limit
    )

    results = [
        result
        for result in candidates
        if _is_relevant(question, result)
    ][:limit]

    if not results:
        return {
            "question": question,
            "sources": [],
            "answer": _no_results_message(question)
        }

    context_parts = []

    for result in results:
        context_parts.append(
            f"Source: {result['source_file']}\n"
            f"Page: {result['page_number']}\n"
            f"Content: {result['text']}"
        )

    context = "\n\n".join(context_parts)

    answer = generate_answer(
        question=question,
        context=context
    )

    sources = [
        {
            "source_file": result["source_file"],
            "page_number": result["page_number"]
        }
        for result in results
    ]

    return {
        "question": question,
        "sources": sources,
        "answer": answer
    }
