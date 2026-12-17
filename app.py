import html
import uuid
from pathlib import Path

import streamlit as st

from policy_core import extract_pdf, retrieve_answer


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Policy Pal",
    page_icon="📘",
    layout="wide"
)
st.markdown("""
<style>
.block-container {
    padding: 1rem;
    max-width: 100%;
}

h1 {
    font-size: clamp(1.6rem, 5vw, 2.5rem);
}

.stButton button {
    width: 100%;
    min-height: 45px;
}

.stTextInput input,
.stTextArea textarea {
    width: 100%;
}

@media (max-width: 768px) {
    .block-container {
        padding: 0.8rem;
    }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap;
    }
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 2. PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

PDF_FOLDER = BASE_DIR / "data" / "pdfs"
UPLOAD_FOLDER = BASE_DIR / "data" / "uploads"

PDF_FOLDER.mkdir(parents=True, exist_ok=True)
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


# ==================================================
# 3. GOVERNMENT PDF DOCUMENTS
# ==================================================

DOCUMENTS = {
    "Consumer Protection Act 2019": "CP_Act_2019.pdf",
    "E-Commerce Rules 2020": "Ecommerce_Rules_2020.pdf",
    "Mediation Rules 2020": "Mediation_Rules_2020.pdf",
    "E-Commerce Corrigendum 2020": "Ecommerce_Corrigendum_2020.pdf",
    "Direct Selling Rules 2021": "Direct_Selling_Rules_2021.pdf"
}


# ==================================================
# 4. CUSTOM CSS
# ==================================================

st.markdown(
    """
    <style>
    .title {
        color: #2563eb;
        font-size: 38px;
        font-weight: bold;
    }

    .subtitle {
        color: #64748b;
        font-size: 17px;
    }

    .evidence {
        background-color: #fff3a6;
        color: #222222;
        padding: 16px;
        border-left: 5px solid #d69e00;
        border-radius: 8px;
        line-height: 1.7;
        overflow-wrap: anywhere;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 5. HEADER
# ==================================================

st.markdown(
    '<div class="title">📘 Policy Pal</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your Government Policy Document Assistant'
    '</div>',
    unsafe_allow_html=True
)

st.write(
    "Ask questions about government documents "
    "and find relevant supporting passages with page citations."
)

st.divider()


# ==================================================
# 6. LOAD PDF AND CACHE EXTRACTION
# ==================================================

@st.cache_data(show_spinner=False)
def load_document(pdf_path, modified_time, file_size):

    return extract_pdf(pdf_path)


# ==================================================
# 7. SIDEBAR
# ==================================================

with st.sidebar:

    st.header("📂 Document Settings")

    selected_document = st.selectbox(
        "Select Government PDF",
        list(DOCUMENTS.keys())
    )

    retrieval_method = st.selectbox(
        "Select Search Method",
        ["TF-IDF", "BM25", "Semantic"]
    )

    st.divider()

    st.subheader("Upload Your Own PDF")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    st.caption(
        "Choose one of the five government PDFs "
        "or upload your own document."
    )


# ==================================================
# 8. QUESTION INPUT
# ==================================================

st.header("🔎 Ask a Question")

question = st.text_area(
    "Enter your question",
    placeholder="Example: What are the rights of consumers?",
    height=110
)

search_button = st.button(
    "Find Answer",
    type="primary",
    use_container_width=True
)


# ==================================================
# 9. SEARCH PROCESS
# ==================================================

if search_button:

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        pdf_path = None
        document_name = None

        # Handle uploaded PDF

        if uploaded_file is not None:

            if uploaded_file.size == 0:

                st.error("The uploaded PDF is empty.")
                st.stop()

            if uploaded_file.size > 25 * 1024 * 1024:

                st.error(
                    "Maximum upload size is 25 MB."
                )
                st.stop()

            # Check PDF signature

            file_content = uploaded_file.getvalue()

            if not file_content.startswith(b"%PDF-"):

                st.error(
                    "The uploaded file does not appear "
                    "to be a valid PDF."
                )
                st.stop()

            unique_name = (
                f"{uuid.uuid4().hex}.pdf"
            )

            pdf_path = UPLOAD_FOLDER / unique_name

            pdf_path.write_bytes(file_content)

            document_name = uploaded_file.name

        else:

            filename = DOCUMENTS[selected_document]

            pdf_path = PDF_FOLDER / filename

            document_name = selected_document

        # Check PDF availability

        if not pdf_path.exists():

            st.error(
                "PDF not found. Run "
                "python scripts/download_data.py "
                "or upload a PDF."
            )

        else:

            try:

                # Extract PDF content

                with st.spinner(
                    "Reading PDF and extracting text and tables..."
                ):

                    stat = pdf_path.stat()

                    chunks = load_document(
                        str(pdf_path),
                        stat.st_mtime_ns,
                        stat.st_size
                    )

                if not chunks:

                    st.error(
                        "No readable text was extracted. "
                        "This PDF may require OCR."
                    )

                else:

                    st.success(
                        f"Loaded {document_name} successfully. "
                        f"Extracted {len(chunks)} chunks."
                    )

                    # Retrieve relevant passages

                    with st.spinner(
                        f"Searching using {retrieval_method}..."
                    ):

                        results = retrieve_answer(
                            question.strip(),
                            chunks,
                            retrieval_method
                        )

                    # Handle missing evidence

                    if not results:

                        st.error(
                            "not found in this document"
                        )

                        st.info(
                            "The retrieval system did not find "
                            "sufficient supporting evidence. "
                            "This does not guarantee that the "
                            "information is absent from the PDF."
                        )

                    else:

                        st.success(
                            "Relevant supporting passages found!"
                        )

                        st.subheader(
                            "📄 Supporting Evidence"
                        )

                        st.write(
                            "The following passages were retrieved "
                            "from the selected document."
                        )

                        # Display evidence and citations

                        for index, result in enumerate(
                            results, start=1
                        ):

                            with st.container(border=True):

                                st.markdown(
                                    f"### Source {index}"
                                )

                                st.markdown(
                                    f"**Document:** {document_name}"
                                )

                                st.markdown(
                                    f"**Page number:** {result['page']}"
                                )

                                safe_text = html.escape(
                                    result["text"]
                                )

                                st.markdown(
                                    f"""
                                    <div class="evidence">
                                        {safe_text}
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )

                                st.caption(
                                    "Retrieval score: "
                                    f"{result['score']:.3f}"
                                )

                        st.divider()

                        st.info(
                            "Please verify important information "
                            "against the original government PDF."
                        )

            except Exception as error:

                st.error(
                    "An error occurred while processing "
                    "the document."
                )

                st.exception(error)


# ==================================================
# 10. MODEL CARD AND LIMITATIONS
# ==================================================

st.divider()

st.header("📋 Limitations / Model Card")

st.warning(
    "Policy Pal is a document research assistant, "
    "not a legal advisor."
)

with st.expander("Purpose and intended use"):

    st.write(
        "Policy Pal helps citizens and small businesses "
        "search public government policy documents "
        "and locate supporting passages."
    )

with st.expander("Data sources"):

    for document in DOCUMENTS:

        st.write("- " + document)

with st.expander("Retrieval methods"):

    st.markdown(
        """
        **TF-IDF:** Finds passages using keyword importance.

        **BM25:** Ranks passages using keyword matching.

        **Semantic Search:** Uses sentence embeddings to find
        passages with similar meaning.
        """
    )

with st.expander("Limitations and risks"):

    st.markdown(
        """
        - Scanned PDFs may require OCR.
        - Complex tables and merged cells may be extracted incorrectly.
        - Table headers and numbers may become separated.
        - The system may retrieve relevant but incomplete passages.
        - Similarity scores are not probabilities of correctness.
        - The application does not automatically verify amendments.
        - The system may incorrectly refuse answerable questions.
        - This tool does not replace professional legal advice.

        Always verify important information in the original PDF.
        """
    )

with st.expander("AI assistance disclosure"):

    st.write(
        "AI assistants were used to support project planning, "
        "code development, debugging and documentation. "
        "The developer is responsible for understanding, "
        "testing and explaining the implementation."
    )


# ==================================================
# 11. FOOTER
# ==================================================

st.divider()

st.caption(
    "Policy Pal | Government Document Question Answering System"
)