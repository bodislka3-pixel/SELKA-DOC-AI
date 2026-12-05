

import sys
from pathlib import Path

import streamlit as st

# =========================================================
# PROJECT CONFIGURATION
# =========================================================

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"

sys.path.insert(0, str(SRC))

from processor import process_pdf
from assistant import ask_question

DATA_DIR = ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "selka.db"
INDEX_DIR = ROOT / "index" / "whoosh"

MAX_FILE_SIZE = 20 * 1024 * 1024

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# =========================================================
# STREAMLIT CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SELKA-DOC-AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# PROFESSIONAL RESPONSIVE DESIGN
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif;
}

.stApp {
    direction: rtl;
}

[data-testid="stSidebar"] {
    direction: rtl;
    text-align: right;
}

[data-testid="stChatMessage"] {
    direction: rtl;
    text-align: right;
    border-radius: 14px;
}

[data-testid="stChatInput"] {
    direction: rtl;
}

.stApp h1, .stApp h2, .stApp h3 {
    font-weight: 800;
}

.main .block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.hero {
    padding: 28px;
    border-radius: 18px;
    background: linear-gradient(120deg, #10243a, #174d68);
    color: white;
    margin-bottom: 25px;
    text-align: right;
}

.hero h1 {
    color: white;
    font-size: 2rem;
    margin-bottom: 8px;
}

.hero p {
    color: #d8e8f1;
    font-size: 1rem;
    margin-bottom: 0;
}

.section-card {
    padding: 18px;
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-radius: 14px;
    margin-bottom: 15px;
}

div.stButton > button {
    border-radius: 10px;
    min-height: 42px;
    font-weight: 700;
}

[data-testid="stFileUploader"] {
    direction: rtl;
    text-align: right;
}

[data-testid="stExpander"] {
    border-radius: 10px;
}

footer {
    visibility: hidden;
}

@media (max-width: 768px) {
    .main .block-container {
        padding: 1rem 0.8rem 2rem 0.8rem;
    }

    .hero {
        padding: 20px 16px;
    }

    .hero h1 {
        font-size: 1.45rem;
    }

    .hero p {
        font-size: 0.9rem;
    }

    [data-testid="stSidebar"] {
        min-width: 0;
    }

    [data-testid="stChatMessage"] {
        padding: 10px;
    }
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <h1>📚 SELKA-DOC-AI</h1>
    <p>
        مساعدك الذكي للبحث داخل الوثائق الإدارية
        <br>
        Recherche documentaire intelligente | العربية والفرنسية
    </p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# SIDEBAR - DOCUMENT MANAGEMENT
# =========================================================

st.sidebar.title("📁 إدارة الوثائق")

st.sidebar.caption(
    "أضف ملفات PDF إلى قاعدة المعرفة ليتمكن المساعد من البحث فيها."
)

uploaded_files = st.sidebar.file_uploader(
    "اختر ملفات PDF",
    type=["pdf"],
    accept_multiple_files=True,
    help="الحد الأقصى لحجم الملف الواحد: 20 ميغابايت."
)

if uploaded_files:
    st.sidebar.info(f"عدد الملفات المختارة: {len(uploaded_files)}")

process_clicked = st.sidebar.button(
    "⚙️ معالجة الوثائق",
    type="primary",
    use_container_width=True,
    disabled=not uploaded_files
)

if process_clicked and uploaded_files:

    st.sidebar.divider()
    st.sidebar.subheader("نتائج المعالجة")

    progress = st.sidebar.progress(0)

    for number, uploaded_file in enumerate(uploaded_files, start=1):

        destination = None
        file_created = False

        try:
            safe_name = Path(uploaded_file.name).name

            if not safe_name or safe_name in (".", ".."):
                raise ValueError("اسم الملف غير صالح.")

            if Path(safe_name).suffix.lower() != ".pdf":
                raise ValueError("يسمح فقط بملفات PDF.")

            uploaded_bytes = uploaded_file.getvalue()

            if not uploaded_bytes:
                raise ValueError("الملف فارغ.")

            if len(uploaded_bytes) > MAX_FILE_SIZE:
                raise ValueError("حجم الملف يتجاوز 20 ميغابايت.")

            if not uploaded_bytes.startswith(b"%PDF-"):
                raise ValueError("الملف ليس PDF صالحاً.")

            destination = UPLOAD_DIR / safe_name

            with destination.open("xb") as output_file:
                file_created = True
                output_file.write(uploaded_bytes)

            with st.sidebar.spinner(f"جاري معالجة {safe_name}..."):

                result = process_pdf(
                    pdf_path=destination,
                    db_path=DB_PATH,
                    index_dir=INDEX_DIR
                )

            st.sidebar.success(
                f"تمت معالجة {result['source_file']}\n"
                f"الصفحات: {result['pages']} | "
                f"المقاطع: {result['chunks']}"
            )

        except FileExistsError:

            st.sidebar.warning(
                f"الملف {uploaded_file.name} موجود مسبقاً. "
                "غيّر اسمه قبل رفعه مجدداً."
            )

        except Exception as error:

            if file_created and destination is not None:
                try:
                    destination.unlink(missing_ok=True)
                except OSError:
                    st.sidebar.warning(
                        "تعذر حذف الملف بعد فشل المعالجة."
                    )

            st.sidebar.error(
                f"فشلت معالجة {uploaded_file.name}: {error}"
            )

        progress.progress(number / len(uploaded_files))

    st.sidebar.success("انتهت عملية معالجة الملفات.")

# =========================================================
# MAIN CONTENT
# =========================================================

st.subheader("💬 اسأل وثائقك")

st.write(
    "اكتب سؤالك بالعربية أو الفرنسية، وسيبحث المساعد "
    "داخل الوثائق المفهرسة ويعرض لك مصادر الإجابة."
)

# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

col1, col2 = st.columns([5, 1])

with col1:
    st.caption("محادثة البحث في الوثائق")

with col2:
    if st.button("🗑️ مسح المحادثة", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# =========================================================
# DISPLAY CONVERSATION
# =========================================================

def display_sources(sources):

    if not sources:
        st.info("لم يتم العثور على مصدر مرتبط بالسؤال.")
        return

    with st.expander("📄 مصادر الإجابة"):

        for source in sources:

            st.markdown(
                f"- **{source['source_file']}** "
                f"— الصفحة {source['page_number']}"
            )


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):
            display_sources(message["sources"])

# =========================================================
# ASK QUESTION
# =========================================================

question = st.chat_input(
    "اكتب سؤالك هنا بالعربية أو الفرنسية..."
)

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("🔍 جاري البحث وتحليل الوثائق..."):

            try:

                result = ask_question(
                    index_dir=str(INDEX_DIR),
                    question=question
                )

                answer = result["answer"]
                sources = result["sources"]

                st.markdown(answer)
                display_sources(sources)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as error:

                st.error(
                    f"حدث خطأ أثناء الإجابة: {error}"
                )

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "SELKA-DOC-AI | Intelligent Document Assistant "
    "| العربية • Français"
)
