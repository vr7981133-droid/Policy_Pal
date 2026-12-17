import re
import fitz
import pdfplumber
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from rank_bm25 import BM25Okapi
from functools import lru_cache 


def extract_pdf(pdf_path):
    chunks = []

    with fitz.open(pdf_path) as document:
        with pdfplumber.open(pdf_path) as table_pdf:

            for page_number, page in enumerate(document, start=1):

                text = page.get_text("text") or ""

                # Extract tables from the same page
                table_text = []

                if page_number <= len(table_pdf.pages):
                    tables = (
                        table_pdf.pages[page_number - 1]
                        .extract_tables() or []
                    )

                    for table in tables:
                        for row in table:
                            cells = [
                                str(cell or "").strip()
                                for cell in row
                            ]

                            if any(cells):
                                table_text.append(
                                    " | ".join(cells)
                                )

                if table_text:
                    text += "\n[TABLE DATA]\n"
                    text += "\n".join(table_text)

                # Split text into paragraphs
                paragraphs = re.split(r"\n\s*\n", text)

                for paragraph in paragraphs:

                    paragraph = re.sub(
                        r"\s+", " ", paragraph
                    ).strip()

                    if len(paragraph) < 35:
                        continue

                    # Keep short paragraphs intact
                    if len(paragraph) <= 1200:
                        chunks.append({
                            "text": paragraph,
                            "page": page_number
                        })

                    else:
                        words = paragraph.split()

                        for start in range(0, len(words), 150):
                            chunk = " ".join(
                                words[max(0, start - 25):start + 175]
                            )

                            chunks.append({
                                "text": chunk,
                                "page": page_number
                            })

    return chunks


def search_tfidf(question, chunks):

    texts = [item["text"] for item in chunks]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    matrix = vectorizer.fit_transform(
        texts + [question]
    )

    scores = cosine_similarity(
        matrix[-1],
        matrix[:-1]
    ).flatten()

    return np.argsort(scores)[::-1], scores


def search_bm25(question, chunks):

    tokenized = [
        item["text"].lower().split()
        for item in chunks
    ]

    model = BM25Okapi(tokenized)

    scores = model.get_scores(
        question.lower().split()
    )

    return np.argsort(scores)[::-1], scores


def search_semantic(question, chunks):

    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    texts = [item["text"] for item in chunks]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True
    )

    question_embedding = model.encode(
        [question],
        normalize_embeddings=True
    )[0]

    scores = np.dot(
        embeddings,
        question_embedding
    )

    return np.argsort(scores)[::-1], scores


def retrieve_answer(question, chunks, method):

    if not chunks:
        return []

    if method == "TF-IDF":
        order, scores = search_tfidf(question, chunks)
        threshold = 0.025

    elif method == "BM25":
        order, scores = search_bm25(question, chunks)
        threshold = 0.0

    else:
        order, scores = search_semantic(question, chunks)
        threshold = 0.22

    best_score = float(scores[order[0]])

    if method == "BM25" and best_score <= 0:
      return []

    if best_score < threshold:
      return []

    results = []

    for index in order[:3]:

        if float(scores[index]) < threshold:
            continue

        item = chunks[int(index)]

        results.append({
            "text": item["text"],
            "page": item["page"],
            "score": float(scores[index])
        })

    return results