"""
Idoma FlashApp — Semantic Vector Search & Grounded RAG Engine
==============================================================

Provides local, offline-capable semantic embedding and vector search over the
130 Idoma homographs / 45 spellings dataset.

Supports:
  - sentence-transformers (if available) for high-quality semantic embeddings
  - faiss for fast vector similarity search
  - chromadb for persistent vector indexing
  - TF-IDF + character n-gram cosine similarity as zero-dependency fallback

The fallback ensures reliable operation on Ubuntu without external API keys
or heavy downloads.
"""

import math
import os
import random
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

# ---------------------------------------------------------------------------
# Optional heavy dependencies — sentence-transformers / faiss / chromadb
# ---------------------------------------------------------------------------
SENTENCE_TRANSFORMERS_AVAILABLE = False
FAISS_AVAILABLE = False
CHROMADB_AVAILABLE = False

try:
    import sentence_transformers
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    pass

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    pass

try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    pass

# ---------------------------------------------------------------------------
# Dataset integration
# ---------------------------------------------------------------------------
try:
    from ids_data import get_all_entries, get_entries_by_word, get_homograph_siblings
    DATA_AVAILABLE = True
except ImportError:
    DATA_AVAILABLE = False

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_TOP_K = 5
DEFAULT_SIMILARITY_THRESHOLD = 0.3
EMBEDDING_DIM = 384  # Default for MiniLM-L6-v2 style embeddings

# ---------------------------------------------------------------------------
# TF-IDF + Character N-Gram Similarity (zero-dependency fallback)
# ---------------------------------------------------------------------------


def _tokenize_ngrams(text: str, n: int = 3) -> List[str]:
    """Extract character n-grams from text, lowercased and stripped."""
    text = text.lower().strip()
    if len(text) < n:
        return [text]
    # Add word boundary markers
    text = f"^{text}$"
    grams = set()
    for i in range(len(text) - n + 1):
        grams.add(text[i : i + n])
    return list(grams)


def _cosine_similarity(vec_a: Counter, vec_b: Counter) -> float:
    """Compute cosine similarity between two Counter-based sparse vectors."""
    if not vec_a or not vec_b:
        return 0.0

    # Dot product
    intersection = set(vec_a.keys()) & set(vec_b.keys())
    dot_product = sum(vec_a[k] * vec_b[k] for k in intersection)

    # Magnitudes
    mag_a = math.sqrt(sum(v ** 2 for v in vec_a.values()))
    mag_b = math.sqrt(sum(v ** 2 for v in vec_b.values()))

    if mag_a == 0 or mag_b == 0:
        return 0.0

    return dot_product / (mag_a * mag_b)


def compute_tfidf_similarity(
    query: str, documents: List[str], use_ngram: bool = True
) -> List[Tuple[int, float]]:
    """
    Compute TF-IDF based similarity between a query and a list of documents.

    Uses character n-grams (default n=3) for robust handling of Idoma orthography.
    Returns list of (doc_index, similarity_score) tuples sorted by score descending.
    """
    if not documents:
        return []

    # Build n-gram representations
    n = 3 if use_ngram else 2

    # Tokenize all documents and query
    doc_ngrams = []
    for doc in documents:
        doc_ngrams.append(_tokenize_ngrams(doc, n))

    query_ngrams = _tokenize_ngrams(query, n)

    # Compute document frequency
    n_docs = len(documents)
    doc_freq = Counter()
    for doc_ngrams_i in doc_ngrams:
        for gram in set(doc_ngrams_i):  # use set to count doc freq once per doc
            doc_freq[gram] += 1

    # IDF weights
    idf = {}
    for gram, freq in doc_freq.items():
        idf[gram] = math.log(n_docs / (1 + freq))

    # Build query vector with IDF weighting
    query_vec = Counter()
    for gram in query_ngrams:
        query_vec[gram] += idf.get(gram, 1.0)

    # Build document vectors and compute similarities
    similarities = []
    for i, doc_ngrams_i in enumerate(doc_ngrams):
        doc_vec = Counter()
        for gram in doc_ngrams_i:
            doc_vec[gram] += idf.get(gram, 1.0)

        sim = _cosine_similarity(query_vec, doc_vec)
        similarities.append((i, sim))

    # Sort by similarity descending
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities


def compute_char_ngram_cosine_similarity(
    query: str, text: str, n: int = 3
) -> float:
    """
    Compute character n-gram cosine similarity between two strings.
    Pure Python/NumPy fallback — no external dependencies required.
    """
    query_grams = set(_tokenize_ngrams(query, n))
    text_grams = set(_tokenize_ngrams(text, n))

    if not query_grams or not text_grams:
        return 0.0

    # Intersection, union for Jaccard-like measure
    intersection = query_grams & text_grams
    union = query_grams | text_grams

    # Cosine-like: |intersection| / sqrt(|query| * |text|)
    # This is a simplified cosine using binary presence vectors
    if len(query_grams) == 0 or len(text_grams) == 0:
        return 0.0

    return len(intersection) / math.sqrt(len(query_grams) * len(text_grams))


# ---------------------------------------------------------------------------
# Sentence-Transformers based embeddings (when available)
# ---------------------------------------------------------------------------


class SentenceTransformerEmbedder:
    """Wrapper for sentence-transformers models when available."""

    def __init__(
        self,
        model_name: str = "all-MiniLM-L6-v2",
        device: Optional[str] = None,
    ):
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError(
                "sentence-transformers is not installed. "
                "Install with: pip install sentence-transformers"
            )
        self.model_name = model_name
        self.device = device or ("cuda" if False else "cpu")
        # When sentence-transformers is available, load the model
        self.model = sentence_transformers.SentenceTransformer(model_name)

    def embed(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a list of texts."""
        if isinstance(texts, str):
            texts = [texts]
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings

    def similarity(self, vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        """Compute cosine similarity between two embedding vectors."""
        if vec_a.ndim == 1:
            vec_a = vec_a.reshape(1, -1)
        if vec_b.ndim == 1:
            vec_b = vec_b.reshape(1, -1)

        # Normalize
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)
        if norm_a == 0 or norm_b == 0:
            return 0.0

        dot = np.dot(vec_a, vec_b.T)
        return float(dot / (norm_a * norm_b))


# ---------------------------------------------------------------------------
# FAISS-based Vector Index (when available)
# ---------------------------------------------------------------------------


class FaissVectorIndex:
    """FAISS-based vector index for fast similarity search."""

    def __init__(self, dimension: int = EMBEDDING_DIM, use_ivf: bool = False):
        self.dimension = dimension
        self.use_ivf = use_ivf

        if not FAISS_AVAILABLE:
            raise ImportError("faiss is not installed")

        self.index = faiss.IndexFlatIP(dimension)  # Inner product (cosine with normalized vectors)

        self.texts: List[str] = []
        self.metadata: List[Dict[str, Any]] = []

    def add(self, vectors: np.ndarray, texts: List[str], metadata: List[Dict[str, Any]]):
        """Add vectors to the index."""
        if len(vectors) != len(texts) or len(vectors) != len(metadata):
            raise ValueError("Vectors, texts, and metadata must have the same length")

        self.index.add(vectors.astype(np.float32))
        self.texts.extend(texts)
        self.metadata.extend(metadata)

    def search(self, vector: np.ndarray, k: int = DEFAULT_TOP_K) -> Tuple[List[float], List[int]]:
        """Search for k nearest neighbors. Returns (distances, indices)."""
        if vector.ndim == 1:
            vector = vector.reshape(1, -1)

        # FAISS IP search returns inner product; for cosine we need normalized vectors
        distances, indices = self.index.search(vector.astype(np.float32), min(k, len(self.index)))

        # Convert inner product to cosine similarity for normalized vectors
        # IP = cos_sim when both are L2-normalized
        similarities = [float(d) for d in distances[0]]
        neighbor_indices = [int(i) for i in indices[0]]

        return similarities, neighbor_indices

    def reset(self):
        """Clear the index."""
        self.index = faiss.IndexFlatIP(self.dimension)
        self.texts = []
        self.metadata = []


# ---------------------------------------------------------------------------
# ChromaDB Persistent Index (when available)
# ---------------------------------------------------------------------------


class ChromaVectorIndex:
    """ChromaDB-based persistent vector index."""

    def __init__(self, persist_directory: str = "./chroma_db"):
        if not CHROMADB_AVAILABLE:
            raise ImportError("chromadb is not installed")

        self.persist_directory = persist_directory

        # Initialize chroma client
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name="idoma_homographs"
        )

    def add(self, vectors: np.ndarray, ids: List[str], metadatas: List[Dict[str, Any]], documents: List[str]):
        """Add vectors to the Chroma index."""
        for v, i, m, d in zip(vectors, ids, metadatas, documents):
            self.collection.add(
                embeddings=[v.tolist()],
                ids=[i],
                metadatas=[m],
                documents=[d],
            )

    def search(self, vector: np.ndarray, k: int = DEFAULT_TOP_K) -> Tuple[List[float], List[str], List[Dict[str, Any]]]:
        """Search for k nearest neighbors."""
        results = self.collection.query(
            query_embeddings=[vector.tolist()],
            n_results=min(k, self.collection.count_or_limit),
        )

        similarities = results.get("similarities", [[0.0]])[0]
        ids = results.get("ids", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        return similarities, ids, metadatas

    def reset(self):
        """Clear the collection."""
        self.client.delete_collection("idoma_homographs")
        self.collection = self.client.get_or_create_collection(
            name="idoma_homographs"
        )


# ---------------------------------------------------------------------------
# Main RAG Engine Class
# ---------------------------------------------------------------------------


class IdomaRAGEngine:
    """
    Semantic vector search engine for Idoma homographs.

    Preferred pipeline:
      1. Try sentence-transformers / faiss / chromadb (in that order)
      2. Fall back to TF-IDF + character n-gram cosine similarity

    All operations are offline and require no API keys.
    """

    def __init__(self, use_sentence_transformers: bool = True):
        self.use_st = use_sentence_transformers and SENTENCE_TRANSFORMERS_AVAILABLE
        self.dimension = EMBEDDING_DIM

        # Always build the TF-IDF fallback index first (zero-dependency,
        # always available). The ST pipeline may augment this later.
        self._documents: List[str] = []
        self._metadata: List[Dict[str, Any]] = []
        self._tfidf_matrix: Any = None
        self._tfidf_vectorizer = None
        self._rebuild_tfidf_index()

        # Initialize the best available pipeline
        if self.use_st:
            try:
                self.embedder = SentenceTransformerEmbedder()
                self.vector_index = FaissVectorIndex(dimension=self.dimension)
                self._use_st_pipeline = True
                self._fallback_method = "tfidf"
                return
            except Exception:
                self.use_st = False
                # Fall through to TF-IDF fallback (already built)

        # TF-IDF + n-gram fallback pipeline (zero-dependency)
        self._use_st_pipeline = False
        self._fallback_method = "tfidf"

    def _rebuild_tfidf_index(self):
        """Rebuild the TF-IDF index from the Idoma dataset."""
        if not DATA_AVAILABLE:
            return

        entries = get_all_entries()
        self._documents = []
        self._metadata = []

        for entry in entries:
            # Create a searchable text from the entry fields
            searchable_parts = [
                entry.get("word", ""),
                entry.get("english_meaning", ""),
                entry.get("tonal_context", ""),
                entry.get("usage_example", ""),
                entry.get("definition", ""),
            ]
            combined = " ".join(searchable_parts)
            self._documents.append(combined)

            # Store metadata
            meta = {
                "id": entry.get("id", ""),
                "word": entry.get("word", ""),
                "spelling_group": entry.get("spelling_group", ""),
                "tonal_context": entry.get("tonal_context", ""),
                "english_meaning": entry.get("english_meaning", ""),
                "usage_example": entry.get("usage_example", ""),
                "definition": entry.get("definition", ""),
            }
            self._metadata.append(meta)

        # Build TF-IDF similarity structures
        if self._documents:
            from sklearn.feature_extraction.text import TfidfVectorizer

            self._tfidf_vectorizer = TfidfVectorizer(
                analyzer="char",
                ngram_range=(3, 5),
                min_df=1,
                max_df=1.0,
            )
            self._tfidf_matrix = self._tfidf_vectorizer.fit_transform(self._documents)

    def set_dataset(self, entries: List[Dict[str, Any]]):
        """Set the dataset entries explicitly."""
        self._rebuild_with_entries(entries)

    def _rebuild_with_entries(self, entries: List[Dict[str, Any]]):
        """Rebuild the index from a provided list of entry dicts."""
        # Reset indices
        self._documents = []
        self._metadata = []

        for entry in entries:
            searchable_parts = [
                entry.get("word", ""),
                entry.get("english_meaning", ""),
                entry.get("tonal_context", ""),
                entry.get("usage_example", ""),
                entry.get("definition", ""),
            ]
            combined = " ".join(searchable_parts)
            self._documents.append(combined)

            meta = {
                "id": entry.get("id", ""),
                "word": entry.get("word", ""),
                "spelling_group": entry.get("spelling_group", ""),
                "tonal_context": entry.get("tonal_context", ""),
                "english_meaning": entry.get("english_meaning", ""),
                "usage_example": entry.get("usage_example", ""),
                "definition": entry.get("definition", ""),
            }
            self._metadata.append(meta)

        # Build TF-IDF if available with sklearn
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer

            self._tfidf_vectorizer = TfidfVectorizer(
                analyzer="char",
                ngram_range=(3, 5),
                min_df=1,
                max_df=1.0,
            )
            self._tfidf_matrix = self._tfidf_vectorizer.fit_transform(self._documents)
        except Exception:
            self._tfidf_vectorizer = None
            self._tfidf_matrix = None

    def query(
        self,
        query: str,
        k: int = DEFAULT_TOP_K,
        return_scores: bool = True,
        return_homograph_siblings: bool = True,
    ) -> Dict[str, Any]:
        """
        Search for the top-k most similar Idoma entries to the query.

        Args:
            query: The user's search query (English meaning, partial word, etc.)
            k: Number of top results to return
            return_scores: Whether to include similarity scores
            return_homograph_siblings: Whether to include homograph disambiguation notes

        Returns:
            Dict with keys:
              - "results": list of matching entry dicts
              - "scores": list of similarity scores (if return_scores)
              - "homograph_siblings": dict mapping word -> list of sibling meanings (if return_homograph_siblings)
              - "method": "sentence-transformers" or "tfidf"
        """
        method = "tfidf"  # default fallback method

        # Try sentence-transformers pipeline if available
        if self._use_st_pipeline and hasattr(self, "embedder"):
            try:
                return self._query_st(query, k, return_scores, return_homograph_siblings)
            except Exception:
                # Fall back to TF-IDF
                pass

        # TF-IDF fallback (always available)
        return self._query_tfidf(query, k, return_scores, return_homograph_siblings)

    def _query_st(
        self,
        query: str,
        k: int,
        return_scores: bool,
        return_homograph_siblings: bool,
    ) -> Dict[str, Any]:
        """Query using sentence-transformers + FAISS."""
        # Embed the query
        query_embedding = self.embedder.embed([query])[0]

        # Search FAISS index
        similarities, indices = self.vector_index.search(query_embedding, k=k)

        # Build results
        results = []
        for idx, score in zip(indices, similarities):
            if idx < 0 or idx >= len(self.vector_index.texts):
                continue
            entry_meta = self.vector_index.metadata[idx]
            results.append({
                "id": entry_meta.get("id", ""),
                "word": entry_meta.get("word", ""),
                "spelling_group": entry_meta.get("spelling_group", ""),
                "tonal_context": entry_meta.get("tonal_context", ""),
                "english_meaning": entry_meta.get("english_meaning", ""),
                "usage_example": entry_meta.get("usage_example", ""),
                "definition": entry_meta.get("definition", ""),
                "similarity_score": round(score, 4),
            })

        # Build homograph siblings info
        homograph_info = {}
        if return_homograph_siblings:
            for result in results:
                word = result["word"]
                siblings = get_homograph_siblings(word)
                if siblings:
                    homograph_info[word] = [
                        {
                            "word": s["word"],
                            "english_meaning": s["english_meaning"],
                            "tonal_context": s["tonal_context"],
                        }
                        for s in siblings
                    ]

        return {
            "results": results,
            "scores": [r["similarity_score"] for r in results] if return_scores else [],
            "homograph_siblings": homograph_info,
            "method": "sentence-transformers",
        }

    def _query_tfidf(
        self,
        query: str,
        k: int,
        return_scores: bool,
        return_homograph_siblings: bool,
    ) -> Dict[str, Any]:
        """Query using TF-IDF + character n-gram cosine similarity."""
        if not self._documents:
            return {
                "results": [],
                "scores": [],
                "homograph_siblings": {},
                "method": "tfidf",
            }

        # Compute TF-IDF similarities
        similarities = compute_tfidf_similarity(query, self._documents, use_ngram=True)

        # Take top-k
        top_k = min(k, len(similarities))
        top_results = similarities[:top_k]

        # Build results
        results = []
        for doc_idx, score in top_results:
            meta = self._metadata[doc_idx]
            results.append({
                "id": meta.get("id", ""),
                "word": meta.get("word", ""),
                "spelling_group": meta.get("spelling_group", ""),
                "tonal_context": meta.get("tonal_context", ""),
                "english_meaning": meta.get("english_meaning", ""),
                "usage_example": meta.get("usage_example", ""),
                "definition": meta.get("definition", ""),
                "similarity_score": round(score, 4),
            })

        # Build homograph siblings info
        homograph_info = {}
        if return_homograph_siblings:
            for result in results:
                word = result["word"]
                siblings = get_homograph_siblings(word)
                if siblings:
                    homograph_info[word] = [
                        {
                            "word": s["word"],
                            "english_meaning": s["english_meaning"],
                            "tonal_context": s["tonal_context"],
                        }
                        for s in siblings
                    ]

        return {
            "results": results,
            "scores": [r["similarity_score"] for r in results] if return_scores else [],
            "homograph_siblings": homograph_info,
            "method": "tfidf",
        }

    def hybrid_search(
        self,
        query: str,
        k: int = DEFAULT_TOP_K,
        st_weight: float = 0.7,
        tfidf_weight: float = 0.3,
    ) -> Dict[str, Any]:
        """
        Hybrid search combining sentence-transformers semantic similarity
        with TF-IDF n-gram similarity.

        Weights should sum to 1.0.
        """
        # Get TF-IDF results
        tfidf_result = self._query_tfidf(query, k=len(self._documents), return_scores=True, return_homograph_siblings=False)

        tfidf_scores = {}
        for i, entry in enumerate(tfidf_result["results"]):
            tfidf_scores[entry["id"]] = tfidf_result["scores"][i] if i < len(tfidf_result["scores"]) else 0.0

        # Get sentence-transformers results if available
        st_result = {}
        if self._use_st_pipeline and hasattr(self, "embedder"):
            try:
                st_result = self._query_st(query, k=len(self._documents), return_scores=True, return_homograph_siblings=False)
                st_scores = {}
                for i, entry in enumerate(st_result["results"]):
                    st_scores[entry["id"]] = st_result["scores"][i] if i < len(st_result["scores"]) else 0.0
            except Exception:
                pass

        # Combine scores
        combined_scores = {}
        all_entry_ids = set(tfidf_scores.keys())
        if st_scores:
            all_entry_ids.update(st_scores.keys())

        for entry_id in all_entry_ids:
            tfidf_s = tfidf_scores.get(entry_id, 0.0)
            st_s = st_scores.get(entry_id, 0.0)
            combined_scores[entry_id] = st_weight * st_s + tfidf_weight * tfidf_s

        # Sort by combined score
        sorted_entries = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)

        # Build final results
        results = []
        for entry_id, combined_score in sorted_entries[:k]:
            # Find the entry in metadata
            for meta in self._metadata:
                if meta.get("id") == entry_id:
                    results.append({
                        "id": meta.get("id", ""),
                        "word": meta.get("word", ""),
                        "spelling_group": meta.get("spelling_group", ""),
                        "tonal_context": meta.get("tonal_context", ""),
                        "english_meaning": meta.get("english_meaning", ""),
                        "usage_example": meta.get("usage_example", ""),
                        "definition": meta.get("definition", ""),
                        "similarity_score": round(combined_score, 4),
                    })
                    break

        # Build homograph siblings info
        homograph_info = {}
        if return_homograph_siblings:
            for result in results:
                word = result["word"]
                siblings = get_homograph_siblings(word)
                if siblings:
                    homograph_info[word] = [
                        {
                            "word": s["word"],
                            "english_meaning": s["english_meaning"],
                            "tonal_context": s["tonal_context"],
                        }
                        for s in siblings
                    ]

        return {
            "results": results,
            "scores": [r["similarity_score"] for r in results],
            "homograph_siblings": homograph_info,
            "method": "hybrid",
        }


# ---------------------------------------------------------------------------
# Grounded RAG Tutor Function
# ---------------------------------------------------------------------------


def ask_idoma_tutor(
    query: str,
    k: int = 3,
    use_llm: bool = False,
    llm_provider: str = "gemini",
) -> Dict[str, Any]:
    """
    Grounded RAG Tutor for Idoma language learners.

    Retrieves the top matching Idoma dictionary entries, synthesizes a
    learner-friendly explanation citing the exact retrieved entries and
    homograph distinctions, and strictly refuses to hallucinate unverified
    Idoma words not found in the retrieved context.

    Args:
        query: The learner's question or search term
        k: Number of top entries to retrieve
        use_llm: Whether to optionally enhance the answer with an LLM
        llm_provider: Which LLM to use ("gemini" or "openai")

    Returns:
        Dict with keys:
            - "answer": The grounded tutor explanation
            - "source_cards": List of retrieved entry cards with details
            - "homograph_disambiguation": Notes on homograph siblings found
            - "refusal_note": Any anti-hallucination disclaimer
            - "method": "tfidf" or "sentence-transformers" or "hybrid"
    """
    from ids_data import get_homograph_siblings

    # Initialize the RAG engine
    engine = IdomaRAGEngine(use_sentence_transformers=True)

    # Query the engine
    search_result = engine.query(
        query=query,
        k=k,
        return_scores=True,
        return_homograph_siblings=True,
    )

    method = search_result.get("method", "tfidf")
    results = search_result.get("results", [])
    scores = search_result.get("scores", [])
    homograph_siblings = search_result.get("homograph_siblings", {})

    # Build source cards for display
    source_cards = []
    for i, result in enumerate(results):
        card = {
            "rank": i + 1,
            "id": result.get("id", ""),
            "word": result.get("word", ""),
            "spelling_group": result.get("spelling_group", ""),
            "tonal_context": result.get("tonal_context", ""),
            "english_meaning": result.get("english_meaning", ""),
            "similarity_score": result.get("similarity_score", 0.0),
            "usage_example": result.get("usage_example", ""),
            "definition": result.get("definition", ""),
        }
        source_cards.append(card)

    # Check if query matches a known word with homograph siblings
    query_lower = query.lower().strip()
    homograph_match = get_entries_by_word(query_lower)
    homograph_notes = []

    if homograph_match:
        for entry in homograph_match:
            siblings = get_homograph_siblings(entry["word"])
            if siblings:
                homograph_notes.append({
                    "word": entry["word"],
                    "meanings": [
                        s["english_meaning"] for s in siblings
                    ],
                    "tonal_distinctions": [
                        s["tonal_context"] for s in siblings
                    ],
                })

    # Synthesize grounded answer
    refusal_note = ""
    if not results:
        refusal_note = (
            "⚠️ **Anti-hallucination:** I couldn't find any Idoma dictionary entries "
            "matching your query in the available dataset. I cannot verify or generate "
            "Idoma words outside the retrieved context. Please try rephrasing your "
            "question or searching for a specific Idoma word."
        )
        return {
            "answer": refusal_note,
            "source_cards": [],
            "homograph_disambiguation": [],
            "refusal_note": refusal_note,
            "method": method,
        }

    # Build the explanation from retrieved entries
    answer_parts = []

    # Start with a friendly introduction
    answer_parts.append(f"Based on the Idoma dictionary, here's what I found for your query: **'{query}'**")

    # List the matching entries
    answer_parts.append("")
    answer_parts.append("**Matching Idoma entries:**")
    for card in source_cards:
        tonal = card.get("tonal_context", "")
        meaning = card.get("english_meaning", "")
        word = card.get("word", "")
        example = card.get("usage_example", "")
        definition = card.get("definition", "")
        score = card.get("similarity_score", 0.0)

        part = f"- **{word}** ({tonal}): *{meaning}*"
        if definition:
            part += f" — {definition}"
        if example:
            part += f" Example: \"{example}\""
        part += f" (similarity: {score:.2f})"
        answer_parts.append(part)

    # Address homograph disambiguation
    if homograph_notes:
        answer_parts.append("")
        answer_parts.append("**Homograph disambiguation:** Some Idoma words share the same spelling but have different meanings depending on tone and context:")
        for note in homograph_notes:
            word = note["word"]
            meanings = note["meanings"]
            tonal_distinctions = note["tonal_distinctions"]
            meaning_list = ", ".join([f"{m} (tone: {t})" for m, t in zip(meanings, tonal_distinctions)])
            answer_parts.append(f"- **{word}** can mean: {meaning_list}")

    # Close with a learning note
    answer_parts.append("")
    answer_parts.append(
        "💡 *Tip: Idoma is a tonal language — the same spelling with different "
        "tones can have completely different meanings. Always pay attention to "
        "the tonal context when learning new words!*"
    )

    answer = "\n".join(answer_parts)

    # Optional LLM enhancement
    if use_llm and (llm_provider == "gemini" or llm_provider == "openai"):
        # Check for API keys
        import os

        api_key = None
        if llm_provider == "gemini":
            api_key = os.environ.get("GEMINI_API_KEY")
        elif llm_provider == "openai":
            api_key = os.environ.get("OPENAI_API_KEY")

        if api_key:
            try:
                enhanced_answer = _enhance_with_llm(
                    answer, query, results, homograph_siblings, llm_provider, api_key
                )
                answer = enhanced_answer
            except Exception:
                # If LLM enhancement fails, keep the grounded answer
                pass

    return {
        "answer": answer,
        "source_cards": source_cards,
        "homograph_disambiguation": homograph_siblings,
        "refusal_note": refusal_note,
        "method": method,
    }


def _enhance_with_llm(
    grounded_answer: str,
    query: str,
    results: List[Dict[str, Any]],
    homograph_siblings: Dict[str, Any],
    llm_provider: str,
    api_key: str,
) -> str:
    """
    Optional LLM enhancement of the grounded RAG answer.

    The LLM receives only the grounded context and is instructed not to
    generate unverified Idoma words. This prevents hallucination while
    allowing the LLM to improve formatting and readability.
    """
    import json

    # Prepare context for the LLM
    context_parts = []
    for i, result in enumerate(results[:3]):
        context_parts.append(
            f"Entry {i+1}: {result.get('word', '')} — {result.get('english_meaning', '')} "
            f"([tonal: {result.get('tonal_context', '')}], sim: {result.get('similarity_score', 0)})"
        )

    context = "\n".join(context_parts)

    # Construct the prompt
    if llm_provider == "gemini":
        prompt = f"""You are a helpful language tutor for the Idoma language (spoken in Benue State, Nigeria).

The user asked: "{query}"

Here is the grounded dictionary context (DO NOT use any Idoma words or meanings outside this context):

{context}

Homograph siblings (words with same spelling but different meanings):
{json.dumps(homograph_siblings, ensure_ascii=False, indent=2)}

Instructions:
1. Synthesize a clear, learner-friendly explanation of what the user is asking about Idoma
2. Cite the exact Idoma entries above by their words and meanings
3. If the user's query involves homographs, clearly distinguish between the different meanings
4. Strictly refuse to hallucinate or invent Idoma words not found in the context above
5. If the context doesn't fully answer the question, say so explicitly
6. Keep the tone educational and helpful
7. Output in English (the user's language)

Grounded answer to improve:
{grounded_answer}

Provide an enhanced version that maintains all grounding and anti-hallucination guarantees while improving readability and structure."""
    else:  # openai
        prompt = f"""You are a helpful language tutor for the Idoma language.

User query: "{query}"

Grounded dictionary context (only use Idoma words and meanings from this context):
{context}

Homograph siblings:
{json.dumps(homograph_siblings, ensure_ascii=False, indent=2)}

Instructions - same as above but for OpenAI API.

Grounded answer:
{grounded_answer}

Enhanced version:"""

    # Import the appropriate library
    if llm_provider == "gemini":
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        return response.text
    else:  # openai
        import openai

        openai.api_key = api_key
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful Idoma language tutor. Always ground your answers in the provided dictionary context. Never hallucinate unverified Idoma words."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
        )
        return response.choices[0].message.content

    return grounded_answer


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python rag_engine.py <query> [k=3]")
        print("Example: python rag_engine.py 'cloth'")
        sys.exit(1)

    query = sys.argv[1]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 3

    print(f"\n=== Idoma RAG Engine Query ===\n")
    print(f"Query: '{query}'\n")

    result = ask_idoma_tutor(query, k=k, use_llm=False)

    print(f"Method: {result.get('method', 'unknown')}")
    print(f"\nAnswer:\n{result.get('answer', 'No answer generated')}\n")

    print(f"Source cards ({len(result.get('source_cards', []))}):")
    for card in result.get("source_cards", []):
        print(f"  {card['rank']}. {card.get('word', '')} — {card.get('english_meaning', '')} "
              f"(tone: {card.get('tonal_context', '')}, sim: {card.get('similarity_score', 0)})")

    if result.get("refusal_note"):
        print(f"\n{result['refusal_note']}")