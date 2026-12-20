"""第 25 课：只把库存查询提供给本机聊天应用。"""
import sys

from mcp.server.mcpserver import MCPServer

from inventory import stock as query_stock

mcp = MCPServer("Warehouse")


@mcp.tool()
def stock(sku: str) -> int:
    """按商品编号查库存。牛奶用 MILK，茶用 TEA。每次只查一种商品。"""
    quantity = query_stock(sku)
    print(f"stock({sku}) → {quantity}", file=sys.stderr)
    return quantity


if __name__ == "__main__":
    print("库存服务  http://127.0.0.1:18769/mcp")
    mcp.run(transport="streamable-http", host="127.0.0.1", port=18769, json_response=True)
