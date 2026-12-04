
# SELKA-DOC-AI

**Local AI-Powered Administrative Document Assistant**

مساعد ذكي لاسترجاع المعلومات من الوثائق الإدارية العربية والفرنسية باستخدام الذكاء الاصطناعي المحلي وتقنيات RAG وOCR.

## 1. Project Overview

SELKA-DOC-AI is a local document retrieval and question-answering application designed for administrative offices and small businesses.

Users can upload PDF documents, ask questions in Arabic or French, and receive answers based on the indexed document content.

The application supports:

- Native text-based PDF documents.
- Scanned PDF documents through OCR.
- Arabic, French, and English text recognition.
- Local AI-powered question answering.
- Document source attribution and page references.
- Local document storage and text indexing.
- Basic protection against duplicate uploaded filenames.

**Project status:** Functional prototype / MVP under development. Not yet production-ready.

## 2. Architecture

The application follows this processing pipeline:

```text
PDF Upload
    |
    v
PDF Text Extraction / OCR
    |
    v
Text Chunking
    |
    v
SQLite Storage
    |
    v
Whoosh Text Indexing
    |
    v
Document Retrieval
    |
    v
Qwen 2.5:7B via Ollama
    |
    v
Answer + Source + Page Number
```

### Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Programming language | Python | Application logic |
| User interface | Streamlit | Document upload and chat |
| PDF extraction | pdfplumber | Native PDF text extraction |
| OCR engine | Tesseract 5 | Scanned document recognition |
| OCR integration | pytesseract | Python interface for Tesseract |
| Arabic shaping | arabic-reshaper | Arabic test document generation |
| Bidirectional text | python-bidi | RTL test document generation |
| Local database | SQLite | Chunk storage |
| Search engine | Whoosh | Text indexing and retrieval |
| LLM runtime | Ollama | Local model execution |
| AI model | qwen2.5:7b | Answer generation |
| PDF generation | ReportLab | Test document generation |
| Image processing | Pillow | Image handling |
| Version control | Git | Source control |

## 3. Document Processing

### 3.1 Native PDF Extraction

The application first attempts to extract text directly from each PDF page using pdfplumber.

When native text is available, OCR is not executed unnecessarily.

### 3.2 Scanned PDF Recognition

When a page has no extractable native text, the application uses Tesseract OCR.

Currently configured OCR languages:

- Arabic: `ara`
- French: `fra`
- English: `eng`

The current OCR strategy uses:

- PSM 6 for the primary recognition pass.
- PSM 11 for supplementary recognition.
- Line merging with similarity-based duplicate reduction.

The extraction process works page by page, allowing PDFs to contain both native-text and scanned pages.

OCR output is not guaranteed to be complete or error-free. Recognition accuracy depends on scan quality, document layout, fonts, and image resolution.

### 3.3 Text Chunking

Extracted document text is divided into overlapping chunks.

Each chunk preserves:

- Unique chunk ID.
- Extracted text.
- Original source filename.
- Page number.

### 3.4 Storage and Search

SQLite stores the extracted chunks and metadata.

Whoosh provides lexical text search over indexed document content.

### 3.5 AI Question Answering

The application retrieves relevant document chunks and passes them to the local Qwen model through Ollama.

The assistant is instructed to:

- Answer using the supplied document context.
- Avoid inventing unsupported information.
- Preserve names, dates, references, and amounts.
- Respond in the language of the question.
- Indicate when the documents do not contain the requested information.

## 4. Project Structure

```text
SELKA-DOC-AI/
|
├── app.py
|
├── src/
│   ├── extractor.py
│   ├── chunker.py
│   ├── storage.py
│   ├── search_engine.py
│   ├── processor.py
│   ├── llm.py
│   └── assistant.py
|
├── tests/
│   ├── test_extractor.py
│   ├── test_chunker.py
│   ├── test_storage.py
│   ├── test_search_engine.py
│   ├── test_integration.py
│   ├── test_processor.py
│   ├── create_arabic_pdf.py
│   ├── create_ocr_test_images.py
│   ├── create_scanned_pdfs.py
│   ├── run_ocr_test.py
│   └── evaluate_rag.py
|
├── data/
│   ├── uploads/
│   └── selka.db
|
├── docs/
├── index/
├── .gitignore
└── README.md
```

Some files and directories are generated locally during application execution and are not intended to be committed to Git.

## 5. Requirements

### Software

- Windows 10 or later.
- Python (development environment tested with Python 3.15.2).
- Ollama.
- Tesseract OCR 5.x.
- Arabic and French Tesseract language data.

### Python Dependencies

Install the required Python packages:

```powershell
python -m pip install streamlit pdfplumber whoosh ollama pytesseract Pillow reportlab arabic-reshaper python-bidi
```

### Tesseract Configuration

Tesseract must be installed separately from Python packages.

The current Windows development setup uses:

```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

The following language files should be available in the Tesseract `tessdata` directory:

```text
ara.traineddata
fra.traineddata
eng.traineddata
```

Check the available languages:

```powershell
tesseract --list-langs
```

If Tesseract is installed but not included in the Windows PATH, configure its executable location:

```powershell
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

The current development environment has been verified with:

- Tesseract 5.4.0.20240606.
- Arabic language data.
- French language data.
- English language data.

### Ollama Configuration

Install Ollama separately and obtain the required model:

```powershell
ollama pull qwen2.5:7b
```

Check the installed model:

```powershell
ollama list
```

The application uses:

```text
qwen2.5:7b
```

## 6. Running the Application

Open PowerShell in the project directory.

Run the Streamlit application:

```powershell
python -m streamlit run app.py
```

The application will normally be available at:

```text
http://localhost:8501
```

Upload PDF documents through the sidebar and ask questions in Arabic or French.

## 7. Running Tests

Run the complete automated test suite:

```powershell
python -m unittest discover -s tests -v
```

The latest verified automated test run completed with:

```text
Ran 18 tests

OK
```

The automated tests cover:

- PDF text extraction.
- OCR fallback behavior.
- Native and scanned page handling.
- Mixed PDF documents.
- OCR error propagation.
- Text chunking and overlap.
- SQLite storage.
- Whoosh indexing and searching.
- Storage and search integration.
- Document processing rollback.

The OCR integration has also been manually tested using scanned Arabic and French PDF documents containing no native text layer.

Manual end-to-end tests confirmed:

- Arabic OCR and information retrieval.
- French OCR and information retrieval.
- Local Qwen answers based on OCR-extracted text.
- Source filename and page attribution.
- A no-answer response when requested information is absent.

## 8. Current Development Status

| Development Area | Status |
|---|---|
| Python environment | Completed |
| Project structure and Git | Completed |
| Native PDF text extraction | Implemented and tested |
| Arabic OCR | Integrated and manually tested |
| French OCR | Integrated and manually tested |
| Text chunking | Implemented and tested |
| SQLite storage | Implemented and tested |
| Whoosh search | Implemented and tested |
| Qwen local integration | Implemented and tested |
| Initial RAG evaluation | Completed |
| Streamlit interface | Implemented and tested |
| Upload validation | Initial validation implemented |
| Processing rollback | Implemented and tested |
| Automated test suite | 18 tests passing |

## 9. Current Limitations

SELKA-DOC-AI is an experimental local MVP. It has not yet undergone production security or reliability certification.

Known limitations include:

1. OCR accuracy may vary according to scan quality, layout, fonts, and image resolution.
2. Arabic OCR requires broader testing on real administrative documents.
3. Combining OCR recognition modes does not guarantee complete text recovery.
4. Whoosh provides lexical search rather than semantic vector retrieval.
5. The current RAG evaluation uses a small synthetic document collection.
6. Recovery between SQLite and Whoosh is compensating rather than fully atomic.
7. Authentication, multi-user access control, encryption, and production backup procedures remain future work.
8. OCR processing time and resource consumption require benchmarking on larger documents.
9. PDF files with some native text and additional image-only content on the same page may require more advanced extraction logic.

## 10. Development Roadmap

- Improve OCR accuracy and document layout handling.
- Expand Arabic and French OCR evaluation datasets.
- Introduce stronger document consistency checks.
- Improve RAG retrieval relevance and evaluation.
- Add document management and duplicate detection.
- Improve error handling and security.
- Expand documentation and deployment instructions.
- Conduct real-world pilot testing with administrative offices.

## 11. Development Principles

- Do not claim a feature is complete without testing it.
- Keep implementation and test results documented.
- Commit successful development stages separately.
- Preserve document source metadata and page references.
- Prefer local processing and data minimization.
- Validate results before introducing new dependencies or architectural complexity.

## 12. Project Goal

The long-term goal of SELKA-DOC-AI is to provide small businesses and administrative offices with a practical local document assistant capable of reading, indexing, and retrieving information from Arabic and French administrative archives.

**SELKA-DOC-AI — Your Documents. Your Data. Your Local AI.**
