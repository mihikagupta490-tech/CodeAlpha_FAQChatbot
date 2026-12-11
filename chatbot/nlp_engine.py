"""NLP engine for FAQ matching using preprocessing, TF-IDF, and cosine similarity."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class FAQChatbot:
    """Load FAQ data and find the most relevant answer with TF-IDF similarity."""

    def __init__(self, data_path: str | Path, threshold: float = 0.55) -> None:
        self.data_path = Path(data_path)
        self.threshold = threshold
        self.faqs: list[dict[str, Any]] = []
        self.vectorizer: TfidfVectorizer | None = None
        self.faq_vectors: Any = None
        self._faq_index_for_document: list[int] = []
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = self._load_nltk_resources()
        self.reload()

    def _load_nltk_resources(self) -> set[str]:
        """Load NLTK resources once, with a safe fallback for offline systems."""
        resources = {
            "corpora/stopwords": "stopwords",
            "corpora/wordnet": "wordnet",
            "corpora/omw-1.4": "omw-1.4",
            "tokenizers/punkt": "punkt",
            "tokenizers/punkt_tab": "punkt_tab",
        }
        missing: list[str] = []
        for path, package in resources.items():
            try:
                nltk.data.find(path)
            except LookupError:
                missing.append(package)

        if missing:
            for package in missing:
                try:
                    nltk.download(package, quiet=True)
                except Exception:
                    pass

        try:
            return set(stopwords.words("english"))
        except LookupError:
            # A small built-in fallback keeps the engine usable without stopwords data.
            return {
                "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
                "of", "to", "for", "from", "in", "on", "at", "by", "with", "and", "or",
                "as", "it", "this", "that", "i", "me", "my", "do", "does", "did", "can",
                "could", "will", "would", "should", "have", "has", "had", "you", "your",
            }

    def preprocess(self, text: str) -> str:
        """Normalize text: lowercase, clean punctuation, tokenize, remove stopwords, lemmatize."""
        if not isinstance(text, str):
            return ""
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            return ""
        try:
            tokens = nltk.word_tokenize(text)
        except (LookupError, Exception):
            tokens = text.split()
        normalized = [
            self.lemmatizer.lemmatize(token)
            for token in tokens
            if token not in self.stop_words and len(token) > 1
        ]
        return " ".join(normalized)

    def reload(self) -> None:
        """Reload FAQ JSON and rebuild TF-IDF vectors dynamically."""
        self.faqs = self._load_dataset()
        documents: list[str] = []
        self._faq_index_for_document = []

        for index, faq in enumerate(self.faqs):
            question = str(faq.get("question", ""))
            alternatives = faq.get("alternatives", [])
            if isinstance(alternatives, list):
                phrasing = [question, *[str(item) for item in alternatives]]
            else:
                phrasing = [question]
            for phrase in phrasing:
                processed = self.preprocess(phrase)
                if processed:
                    documents.append(processed)
                    self._faq_index_for_document.append(index)

        self.vectorizer = None
        self.faq_vectors = None

        if not documents:
            return

        try:
            self.vectorizer = TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                sublinear_tf=True,
            )
            self.faq_vectors = self.vectorizer.fit_transform(documents)
        except (ValueError, Exception):
            self.vectorizer = None
            self.faq_vectors = None

    def _load_dataset(self) -> list[dict[str, Any]]:
        """Load and validate the FAQ dataset, normalizing browse-safe fields."""
        if not self.data_path.exists():
            raise FileNotFoundError(f"FAQ dataset not found: {self.data_path}")
        try:
            with self.data_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"FAQ dataset contains invalid JSON: {exc}") from exc
        except (OSError, UnicodeDecodeError) as exc:
            raise RuntimeError(f"Unable to read FAQ dataset: {exc}") from exc

        if not isinstance(data, list):
            raise ValueError("FAQ dataset must be a JSON list")

        valid: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        for item in data:
            if not isinstance(item, dict):
                continue
            faq_id = str(item.get("id", "")).strip()
            question = str(item.get("question", "")).strip()
            answer = str(item.get("answer", "")).strip()
            category = str(item.get("category", "General")).strip() or "General"
            alternatives = item.get("alternatives", [])
            if not isinstance(alternatives, list):
                alternatives = []

            if not faq_id or not question or not answer or faq_id in seen_ids:
                continue

            seen_ids.add(faq_id)
            valid.append({
                "id": faq_id,
                "question": question,
                "alternatives": [str(value).strip() for value in alternatives if str(value).strip()],
                "category": category,
                "answer": answer,
            })
        return valid

    def get_categories(self) -> list[str]:
        """Return sorted unique categories."""
        return sorted({str(faq["category"]) for faq in self.faqs if faq.get("category")})

    def get_faqs(self) -> list[dict[str, Any]]:
        """Return FAQ records for API browsing."""
        return self.faqs

    def find_answer(self, question: str) -> dict[str, Any]:
        """Find the best FAQ match or return a fallback response."""
        processed = self.preprocess(question)
        if not processed:
            return self._result(False, "", "", 0.0, "Please type a question so I can help you.")

        if not self.faqs or self.vectorizer is None or self.faq_vectors is None:
            return self._result(False, "", "", 0.0, "The FAQ knowledge base is unavailable right now. Please try again later.")

        try:
            query_vector = self.vectorizer.transform([processed])
            scores = cosine_similarity(query_vector, self.faq_vectors)[0]
            if scores.size == 0:
                raise ValueError("No similarity scores generated")
            best_document = int(scores.argmax())
            score = float(scores[best_document])
            faq_index = self._faq_index_for_document[best_document]
            faq = self.faqs[faq_index]
        except Exception:
            return self._result(False, "", "", 0.0, "I could not process that question. Please rephrase it and try again.")

        if score < self.threshold:
            return self._result(False, "", "", score, "I'm not confident about that match. Please rephrase your question or browse the FAQ categories.")

        return self._result(
            True,
            str(faq.get("question", "")),
            str(faq.get("category", "General")),
            score,
            str(faq.get("answer", "")),
            str(faq.get("id", "")),
        )

    @staticmethod
    def _result(
        matched: bool,
        matched_question: str,
        category: str,
        score: float,
        answer: str,
        faq_id: str = "",
    ) -> dict[str, Any]:
        return {
            "success": True,
            "matched": matched,
            "answer": answer,
            "faq_id": faq_id,
            "matched_question": matched_question,
            "category": category,
            "similarity_score": round(score, 4),
        }
