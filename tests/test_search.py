"""只测试检索逻辑和工具接口，不需要安装模型。"""
import unittest
from unittest.mock import patch

from mcp import Client
from knowledge import search_docs, terms
from rerank import rerank
from semantic import cosine
from server import build_server


class RetrievalTests(unittest.IsolatedAsyncioTestCase):
    def test_rerank_is_only_a_permutation(self):
        hits = [{"quote": word} for word in ("资料甲", "资料乙", "资料丙")]
        with patch("rerank.local_chat", return_value={"content": "[3, 1, 2]"}):
            self.assertEqual(rerank("问题", hits), [hits[2], hits[0], hits[1]])
        for bad in ("[3, 1]", "[1, 1]", "[2]", "[true, 2]"):
            with patch("rerank.local_chat", return_value={"content": bad}):
                with self.assertRaises(ValueError):
                    rerank("问题", hits[:2])

    def test_literal_terms(self):
        self.assertEqual(terms("一箱装几瓶"), {"一箱", "箱装", "装几", "几瓶"})
        self.assertEqual(search_docs("一箱装几瓶"), [])
        self.assertEqual(search_docs("整箱发货")[0]["score"], 3)

    def test_cosine(self):
        self.assertAlmostEqual(cosine([1, 0], [3, 0]), 1)
        self.assertAlmostEqual(cosine([1, 0], [0, 1]), 0)
        for invalid in ([0, 0], [1], [float("nan"), 0]):
            with self.assertRaises(ValueError):
                cosine([1, 0], invalid)

    async def test_search_tool_with_fake_vectors(self):
        # 测试向量只用来验证排序和字段对应，不预测真实模型的排名。
        vectors = [[1, 0], [0, 1], [2, 0], [-1, 0]]
        with patch("semantic.embed", return_value=vectors):
            async with Client(build_server(True, "test-model")) as client:
                names = [t.name for t in (await client.list_tools()).tools]
                self.assertEqual(names.count("search_docs"), 1)
                result = await client.call_tool("search_docs", {"query": "一箱装几瓶"})
                hits = result.structured_content["result"]
                self.assertEqual([h["score"] for h in hits], [1, 0, -1])
                self.assertEqual(hits[0]["source"], "发货规则.txt")
                self.assertIn("每箱 12 瓶", hits[0]["quote"])
