"""从第 5 课开始使用的完整答案。不开启 --extended 时只提供两个数学工具。"""
import argparse
import sys

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from inventory import price_cents, stock
from knowledge import list_files, read_text as read_allowed, search_docs

HOST = "127.0.0.1"
PORT = 18767
URL = f"http://{HOST}:{PORT}/mcp"


def build_server(extended=False):
    mcp = MCPServer("Practice")

    @mcp.tool()
    def multiply(a: int, b: int) -> int:
        """计算两个整数的乘积。"""
        print(f"服务端收到 multiply({a}, {b})", file=sys.stderr)
        return a * b

    @mcp.tool()
    def subtract(a: int, b: int) -> int:
        """从整数 a 中减去整数 b，返回 a - b。"""
        print(f"服务端收到 subtract({a}, {b})", file=sys.stderr)
        return a - b

    if extended:
        @mcp.tool()
        def read_text(name: str) -> str:
            """按文件名读取课程的库存记录.txt、发货规则.txt 或退货规则.txt。"""
            try:
                return read_allowed(name)
            except ValueError as exc:
                raise ToolError(str(exc)) from exc

        for function in (list_files, price_cents, stock, search_docs):
            mcp.tool()(function)
    return mcp


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--http", action="store_true")
    parser.add_argument("--extended", action="store_true")
    args = parser.parse_args()
    service = build_server(args.extended)
    if args.http:
        print("本机 MCP 地址", URL)
        service.run(transport="streamable-http", host=HOST, port=PORT,
                    streamable_http_path="/mcp", json_response=True)
    else:
        service.run(transport="stdio")
