"""第 1～7 课。独立的小服务器。先读这里，再看 server.py。"""
import sys

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("FirstLab")


@mcp.tool()
def add(a: int, b: int) -> int:
    """返回两个整数的和。"""
    return a + b


@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    """读取指定名字的问候语。"""
    return f"你好，{name}！"


@mcp.prompt()
def greet_user(name: str, style: str = "friendly") -> str:
    """生成一条给写作助手的指令。"""
    tone = {"friendly": "亲切", "formal": "正式"}.get(style, "自然")
    return f"请用{tone}的语气向{name}问好。"


# 第 5、6 课在这里添加新工具。只在直接运行时启动 stdio。
if __name__ == "__main__":
    print("FirstLab 已启动", file=sys.stderr)
    mcp.run(transport="stdio")
