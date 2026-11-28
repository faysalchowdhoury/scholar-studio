"""Exemplar store for retrieval-augmented revision: ChromaDB when installed, JSONL otherwise.

The JSONL fallback keeps the pipeline usable on machines without ``chromadb``; it supports
upsert and a simple token-overlap query so tests and CI never need the heavy dependency.
"""

from __future__ import annotations

import re
from pathlib import Path

from studio_common import DATA, read_jsonl, write_json

CHROMA_DIR = DATA / "chroma"
JSONL_DIR = DATA / "rag"


def _client():
    try:
        import chromadb
    except ImportError:
        return None
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_DIR))


def backend() -> str:
    return "chromadb" if _client() is not None else "jsonl"


def upsert(collection: str, ids: list[str], documents: list[str],
           metadatas: list[dict] | None = None) -> int:
    if not ids:
        return 0
    metadatas = metadatas or [{} for _ in ids]
    metadatas = [{k: v for k, v in m.items() if isinstance(v, (str, int, float, bool))}
                 or {"_": ""} for m in metadatas]
    client = _client()
    if client is not None:
        col = client.get_or_create_collection(collection)
        col.upsert(ids=ids, documents=documents, metadatas=metadatas)
        return len(ids)
    path = JSONL_DIR / f"{collection}.jsonl"
    rows = {r["id"]: r for r in read_jsonl(path)}
    for i, d, m in zip(ids, documents, metadatas):
        rows[i] = {"id": i, "document": d, "metadata": m}
    path.parent.mkdir(parents=True, exist_ok=True)
    import json

    path.write_text("".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n"
                            for r in rows.values()), encoding="utf-8")
    return len(ids)


def query(collection: str, text: str, k: int = 5) -> list[dict]:
    client = _client()
    if client is not None:
        col = client.get_or_create_collection(collection)
        res = col.query(query_texts=[text], n_results=k)
        return [{"id": i, "document": d, "metadata": m} for i, d, m in
                zip(res["ids"][0], res["documents"][0], res["metadatas"][0])]
    q = set(re.findall(r"[a-z]{3,}", text.lower()))
    rows = read_jsonl(JSONL_DIR / f"{collection}.jsonl")
    scored = sorted(rows, key=lambda r: -len(q & set(re.findall(r"[a-z]{3,}",
                                                                r["document"].lower()))))
    return scored[:k]


def stats() -> dict:
    out = {"backend": backend()}
    if out["backend"] == "jsonl":
        for p in sorted(Path(JSONL_DIR).glob("*.jsonl")):
            out[p.stem] = len(read_jsonl(p))
    return out


def snapshot(path: Path) -> Path:
    return write_json(path, stats())
