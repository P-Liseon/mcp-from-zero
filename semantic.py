"""第 27 课选做：让本机嵌入模型给三份练习文档排序。"""
import json
import math
from contextlib import closing
from http.client import HTTPConnection

from knowledge import DOCUMENTS, read_text

DEFAULT_MODEL = "text-embedding-nomic-embed-text-v1.5"


def cosine(a, b):
    """比较向量方向。长度不一致或零向量不能参与本次比较。"""
    length = math.hypot(*a) * math.hypot(*b)
    if not length or not math.isfinite(length) or len(a) != len(b):
        raise ValueError("请检查向量维数、长度和数值。")
    return math.fsum(x * y for x, y in zip(a, b)) / length


def embed(texts, model):
    body = json.dumps({"model": model, "input": texts}).encode()
    with closing(HTTPConnection("127.0.0.1", 1234, timeout=60)) as api:
        api.request("POST", "/v1/embeddings", body, {"Content-Type": "application/json"})
        response = api.getresponse()
        if response.status != 200:
            raise ValueError(f"嵌入接口 HTTP {response.status}，请检查模型 ID 和批量输入支持。")
        rows = json.loads(response.read())["data"]
    rows.sort(key=lambda row: row["index"])
    if [row["index"] for row in rows] != list(range(len(texts))):
        raise ValueError("嵌入接口返回的向量与输入未一一对应。")
    return [row["embedding"] for row in rows]


def rank_docs(query: str, model: str) -> list[dict]:
    if not query.strip():
        raise ValueError("请输入查询内容。")
    docs = [read_text(name) for name in DOCUMENTS]
    # Nomic 的检索模型区分问题和文档。其他模型的输入格式请参照模型说明。
    if "nomic-embed-text" in model.lower():
        texts = ["search_query: " + query] + ["search_document: " + text for text in docs]
    else:
        texts = [query, *docs]
    question, *vectors = embed(texts, model)
    hits = [
        {"source": name, "quote": text.strip(), "score": cosine(question, vector)}
        for name, text, vector in zip(DOCUMENTS, docs, vectors, strict=True)
    ]
    # 保留全部候选，方便检查排在后面的证据。先排序再舍入。
    hits.sort(key=lambda item: item["score"], reverse=True)
    for hit in hits:
        hit["score"] = round(hit["score"], 5)
    return hits
