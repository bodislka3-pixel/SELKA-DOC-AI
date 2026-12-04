import ollama


MODEL_NAME = "qwen2.5:7b"


def generate_answer(question, context):
    """
    Generate an answer using Qwen based on retrieved documents.
    """

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not context.strip():
        return "لم أعثر على معلومات كافية للإجابة عن هذا السؤال في الوثائق."

    system_prompt = """
You are SELKA-DOC-AI, an administrative document assistant.

Your task is to answer questions using ONLY the provided document context.

Rules:
1. Never invent information.
2. If the answer is not in the context, clearly say so.
3. Answer in the same language as the user's question.
4. Be clear, precise, and professional.
5. Do not use outside knowledge.
6. Preserve names, dates, amounts, and administrative references exactly.
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": (
                    f"DOCUMENT CONTEXT:\n{context}\n\n"
                    f"QUESTION:\n{question}"
                )
            }
        ],
        options={
            "temperature": 0.1
        }
    )

    return response.message.content.strip()