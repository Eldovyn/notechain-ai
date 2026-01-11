from __future__ import annotations
from ..config import gemini_api_key
from typing import List, Dict, Any, Tuple
import numpy as np
from google import genai
from google.genai import types


class SearchEngine:

    def __init__(self):
        self.client = genai.Client(api_key=gemini_api_key)

    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding untuk semantic similarity.
        Task type disarankan supaya matching lebih bagus untuk pencarian. :contentReference[oaicite:4]{index=4}
        """
        res = self.client.models.embed_content(
            model="gemini-embedding-001",
            contents=text,
            config=types.EmbedContentConfig(task_type="SEMANTIC_SIMILARITY"),
        )
        return np.array(res.embeddings[0].values, dtype=np.float32)

    def cosine_sim(self, a: np.ndarray, b: np.ndarray) -> float:
        """Cosine similarity: makin mendekati 1 makin mirip. :contentReference[oaicite:5]{index=5}"""
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        if denom == 0:
            return 0.0
        return float(np.dot(a, b) / denom)

    # --- Index builder ---
    def build_title_index(self, notes: List[Dict[str, Any]]) -> Dict[str, np.ndarray]:
        """
        Buat cache embedding per note_id.
        Jalankan sekali saat startup / setelah ada note baru.
        """
        index: Dict[str, np.ndarray] = {}
        for n in notes:
            note_id = n["id"]
            title = n.get("title", "")
            if title.strip():
                index[note_id] = self.embed_text(title)
        return index

    # --- Search ---
    def search_notes_by_similar_title(
        self,
        notes: List[Dict[str, Any]],
        index: Dict[str, np.ndarray],
        query: str,
        top_k: int = 5,
        min_score: float = 0.35,
    ) -> List[Dict[str, Any]]:
        """
        Return notes paling mirip judulnya dengan query.
        - min_score: threshold biar hasil nggak “ngaco”
        """
        qvec = self.embed_text(query)

        scored: List[Tuple[float, Dict[str, Any]]] = []
        for n in notes:
            nid = n["id"]
            vec = index.get(nid)
            if vec is None:
                # fallback: kalau belum ada di index, embed sekarang (opsional)
                title = n.get("title", "")
                if not title.strip():
                    continue
                vec = self.embed_text(title)
                index[nid] = vec

            score = self.cosine_sim(qvec, vec)
            if score >= min_score:
                scored.append((score, n))

        scored.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, n in scored[:top_k]:
            results.append(
                {
                    "id": n["id"],
                    "title": n.get("title"),
                    "summary": n.get("summary"),
                    "tags": n.get("tags", []),
                    "score": round(score, 4),
                }
            )
        return results
