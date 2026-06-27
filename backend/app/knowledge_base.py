"""
Organizational Knowledge retrieval.

Uses TF-IDF + cosine similarity (scikit-learn, runs fully offline) instead of
an embeddings API, so retrieval works in pure MOCK mode and costs nothing.
This is the "Knowledge Retrieval Agent"'s tool.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.database import db, loads


class KnowledgeBase:
    def __init__(self):
        self._docs = []
        self._vectorizer = None
        self._matrix = None
        self.refresh()

    def refresh(self):
        try:
            with db() as conn:
                rows = conn.execute("SELECT id, title, category, content FROM knowledge_docs").fetchall()
        except Exception:
            rows = []
        self._docs = [dict(r) for r in rows]
        if self._docs:
            corpus = [d["title"] + " " + d["content"] for d in self._docs]
            self._vectorizer = TfidfVectorizer(stop_words="english")
            self._matrix = self._vectorizer.fit_transform(corpus)

    def search(self, query: str, top_k: int = 3):
        if not self._docs or self._vectorizer is None:
            return []
        q_vec = self._vectorizer.transform([query])
        sims = cosine_similarity(q_vec, self._matrix).flatten()
        ranked = sorted(zip(self._docs, sims), key=lambda x: x[1], reverse=True)
        return [
            {**d, "relevance": round(float(score), 3)}
            for d, score in ranked[:top_k] if score > 0.02
        ]


knowledge_base = KnowledgeBase()