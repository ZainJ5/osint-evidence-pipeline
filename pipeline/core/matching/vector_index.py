"""In-memory cosine-similarity index. One NumPy matrix product scores every vector (NFR-03: 10,000 in < 300 ms)."""

import numpy as np

from pipeline.core.errors import MatchingError


class InMemoryVectorIndex:
    """Cosine-similarity index over embeddings."""

    def __init__(self):
        self._vectors: dict[str, np.ndarray] = {}
        self._built: tuple[list[str], np.ndarray, np.ndarray] | None = None  # ids, matrix, row norms

    def __len__(self) -> int:
        return len(self._vectors)

    def upsert(self, node_id: str, vector: list[float]) -> None:
        self._vectors[node_id] = np.asarray(vector, dtype=float)  # converted here, not on the first search
        self._built = None

    def search(self, query: list[float], k: int) -> list[tuple[str, float]]:
        """Top-k (node_id, cosine) pairs, highest first; equal scores are ordered by node_id."""
        if not self._vectors:
            return []
        ids, matrix, norms = self._matrix(len(query))
        q = np.asarray(query, dtype=float)
        dots, denominators = matrix @ q, norms * np.linalg.norm(q)
        scores = np.divide(dots, denominators, out=np.zeros_like(dots), where=denominators != 0)
        order = np.argsort(-scores, kind="stable")[: max(k, 0)]  # ids are sorted, so ties keep id order
        return [(ids[i], float(scores[i])) for i in order]

    def _matrix(self, dim: int) -> tuple[list[str], np.ndarray, np.ndarray]:
        """Built once per change instead of recomputing every stored norm on each query."""
        if self._built is None:
            ids = sorted(self._vectors)
            dims = {len(self._vectors[i]) for i in ids}
            if len(dims) != 1:
                raise MatchingError("stored vectors have different dimensions", context={"dims": sorted(dims)})
            matrix = np.vstack([self._vectors[i] for i in ids])
            self._built = (ids, matrix, np.linalg.norm(matrix, axis=1))
        ids, matrix, norms = self._built
        if matrix.shape[1] != dim:
            raise MatchingError("vector dimensions differ", context={"query": dim, "stored": matrix.shape[1]})
        return ids, matrix, norms
