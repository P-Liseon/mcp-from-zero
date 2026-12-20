"""只读取随课程分发的文字样本。样例检索按相邻汉字匹配，故意不需要向量模型。"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent / "data"
DOCUMENTS = ("库存记录.txt", "发货规则.txt", "退货规则.txt")


def list_files() -> list[str]:
    """列出练习目录第一层的文件和子目录名称。"""
    return sorted(entry.name for entry in ROOT.iterdir())


def read_text(name: str) -> str:
    """按完整文件名读取练习文档。只接受发货规则.txt、退货规则.txt、库存记录.txt。"""
    if name not in DOCUMENTS:
        raise ValueError("请选择练习目录中允许阅读的文件。")
    path = ROOT / name
    if path.is_symlink() or path.resolve().parent != ROOT or not path.is_file():
        raise ValueError("拒绝链接和目录外文件。")
    with path.open(encoding="utf-8") as f:
        return f.read(2000)


def terms(text: str) -> set[str]:
    text = "".join(re.findall(r"[\w]+", text.lower()))
    return {text[i:i + 2] for i in range(len(text) - 1)}


def search_docs(query: str) -> list[dict]:
    """查找练习仓库的发货、退货或库存记录，返回最多两段原文及出处。"""
    hits = []
    for name in DOCUMENTS:
        text = read_text(name)
        score = len(terms(query) & terms(text))
        if score:
            hits.append({"source": name, "quote": text.strip(), "score": score})
    return sorted(hits, key=lambda h: -h["score"])[:2]
