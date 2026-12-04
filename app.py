
import sys
from pathlib import Path

import streamlit as st


# Project paths

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"

sys.path.insert(0, str(SRC))

from processor import process_pdf
from assistant import ask_question


DATA_DIR = ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "selka.db"
INDEX_DIR = ROOT / "index" / "whoosh"

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# Streamlit configuration

st.set_page_config(
    page_title="SELKA-DOC-AI",
    page_icon="📚",
    layout="wide"
)

st.title("📚 SELKA-DOC-AI")

st.caption(
    "Assistant intelligent de recherche documentaire | العربية والفرنسية"
)


# Interface styling

st.markdown("""
<style>
    .stApp {
        direction: rtl;
    }

    [data-testid="stChatMessage"] {
        text-align: right;
    }
</style>
""", unsafe_allow_html=True)


# Document management

st.sidebar.title("إدارة الوثائق")

st.sidebar.write(
    "ارفع ملفات PDF لإضافتها إلى قاعدة المعرفة."
)

uploaded_files = st.sidebar.file_uploader(
    "اختر ملفات PDF",
    type=["pdf"],
    accept_multiple_files=True,
    help="الحد الأقصى لحجم الملف الواحد: 20 ميغابايت."
)


if st.sidebar.button(
    "معالجة الوثائق",
    type="primary",
    disabled=not uploaded_files
):

    for uploaded_file in uploaded_files:

        destination = None
        file_created = False

        try:
            # Sanitize the uploaded filename.

            safe_name = Path(uploaded_file.name).name

            if not safe_name or safe_name in (".", ".."):
                raise ValueError("اسم الملف غير صالح.")

            if Path(safe_name).suffix.lower() != ".pdf":
                raise ValueError("يسمح فقط بملفات PDF.")

            # Read uploaded file bytes.

            uploaded_bytes = uploaded_file.getvalue()

            if not uploaded_bytes:
                raise ValueError("الملف فارغ.")

            if len(uploaded_bytes) > MAX_FILE_SIZE:
                raise ValueError(
                    "حجم الملف يتجاوز الحد المسموح (20 MB)."
                )

            # Validate PDF signature.

            if not uploaded_bytes.startswith(b"%PDF-"):
                raise ValueError(
                    "الملف لا يحمل توقيع PDF صالحاً."
                )

            destination = UPLOAD_DIR / safe_name

            # Create the file exclusively.
            # This prevents overwriting an existing file.

            with destination.open("xb") as output_file:
                file_created = True
                output_file.write(uploaded_bytes)

            # Process the uploaded PDF.

            result = process_pdf(
                pdf_path=destination,
                db_path=DB_PATH,
                index_dir=INDEX_DIR
            )

            st.sidebar.success(
                f"تمت معالجة {result['source_file']} "
                f"({result['pages']} صفحة، "
                f"{result['chunks']} مقطع)"
            )

        except FileExistsError:

            st.sidebar.error(
                f"الملف {uploaded_file.name} موجود مسبقاً. "
                "غيّر اسمه قبل رفعه مجدداً."
            )

        except Exception as error:

            # Remove only a file created by this upload attempt.

            if file_created and destination is not None:

                try:
                    destination.unlink(missing_ok=True)

                except OSError:
                    st.sidebar.warning(
                        "تعذر حذف الملف المؤقت بعد فشل المعالجة."
                    )

            st.sidebar.error(
                f"خطأ في {uploaded_file.name}: {error}"
            )


# Question and answer section

st.divider()

st.subheader("💬 اسأل وثائقك")

st.write(
    "اطرح سؤالك بالعربية أو الفرنسية، "
    "وسيبحث المساعد عن الإجابة داخل الوثائق المفهرسة."
)


# Initialize conversation history.

if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous messages.

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            with st.expander("مصادر الإجابة"):

                for source in message["sources"]:

                    st.write(
                        f"📄 {source['source_file']} "
                        f"— الصفحة {source['page_number']}"
                    )


# Receive a new question.

question = st.chat_input("اكتب سؤالك هنا...")


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("جاري البحث وتحليل الوثائق..."):

            try:
                result = ask_question(
                    index_dir=str(INDEX_DIR),
                    question=question
                )

                answer = result["answer"]
                sources = result["sources"]

                st.markdown(answer)

                if sources:

                    with st.expander("مصادر الإجابة"):

                        for source in sources:

                            st.write(
                                f"📄 {source['source_file']} "
                                f"— الصفحة {source['page_number']}"
                            )

                else:

                    st.info(
                        "لم يتم العثور على مصدر مرتبط بالسؤال."
                    )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as error:

                st.error(
                    f"حدث خطأ أثناء الإجابة: {error}"
                )
