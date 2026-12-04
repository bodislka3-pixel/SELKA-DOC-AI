from search_engine import search_chunks
from llm import generate_answer


def ask_question(index_dir, question, limit=5):
    """
    Search indexed documents and generate an answer.
    """

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    results = search_chunks(
        index_dir=index_dir,
        query=question,
        limit=limit
    )

    if not results:
        return {
            "question": question,
            "sources": [],
            "answer": "لم أعثر على وثائق تحتوي على معلومات مرتبطة بسؤالك."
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