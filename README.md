# 📘 Policy Pal

### Ask Questions Over Government Policy PDFs

## 1. Project Overview

Policy Pal is an AI-powered document question-answering application that helps users find information from government policy PDFs.

Users can upload or select a government PDF and ask questions. The system retrieves relevant passages and displays page-number references.

## 2. Problem Statement

Government policy documents are often lengthy and difficult to understand. Finding specific information manually takes time.

Policy Pal makes it easier to search and retrieve relevant information.

## 3. Technologies Used

- Python
- Streamlit
- PyMuPDF
- pdfplumber
- Scikit-learn
- Rank-BM25
- Sentence Transformers
- all-MiniLM-L6-v2

## 4. Retrieval Methods

- TF-IDF
- BM25
- Semantic Search

## 5. Project Structure

- app.py
- policy_core.py
- requirements.txt
- scripts/download_data.py
- scripts/evaluate.py
- data/pdfs/

## 6. Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

Download government PDFs:

```bash
python scripts/download_data.py
```

Run the application:

```bash
streamlit run app.py
```

## 7. Evaluation

Evaluation uses a 30-question test set.

Metrics:

- Retrieval Hit@K
- Answer Accuracy
- Table Question Accuracy
- Correct Refusal Rate

Actual evaluation results will be added after testing.

## 8. Limitations

- Scanned PDFs may not extract correctly without OCR.
- Complex tables may be difficult to interpret.
- Retrieved passages may not always contain the complete answer.
- Semantic search may miss exact legal wording.

## 9. What Failed

Document extraction, table parsing, and retrieval errors will be documented here based on actual testing.

## 10. Model Information

Model: all-MiniLM-L6-v2

Purpose: Text embeddings and semantic search.

License: Apache 2.0.
