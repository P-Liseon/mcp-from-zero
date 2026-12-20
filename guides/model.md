[课程目录](../README.md) · [第 9 课](../lessons/09.md) · [第 21 课](../lessons/21.md)

# 把回放换成本机模型

课程没有绑定模型品牌。需要一个能通过 OpenAI 兼容的 Chat Completions API 返回 tool_calls 的本机服务。没有模型也可以走回放路线。这里以 LM Studio 为例，Qwen 系列是可选项。

## 先把模型连接单独跑通

在 LM Studio 加载能在自己设备上运行、支持工具的模型。启动本地 API 服务，记下端口和模型标识。加载模型、启动 API、启动 MCP 是三个独立动作。可对照 [LM Studio 工具调用文档](https://lmstudio.ai/docs/developer/openai-compat/tools)。

若服务地址是 `http://127.0.0.1:1234/v1`，在浏览器打开 [模型清单](http://127.0.0.1:1234/v1/models)。复制聊天模型的 id，避开仅做文本嵌入的模型。把下方占位文字替换掉。

**Windows PowerShell**

```powershell
$env:COURSE_MODEL = "把这里换成实际模型ID"
$env:COURSE_BASE = "http://127.0.0.1:1234/v1"
python lab.py 9 --live
```

**macOS 或 Linux**

```bash
export COURSE_MODEL="把这里换成实际模型ID"
export COURSE_BASE="http://127.0.0.1:1234/v1"
python lab.py 9 --live
```

设置仅作用于当前终端及其子进程。示例客户端只访问本机，未实现携带 API 密钥的服务。不要为了练习关闭已有系统的认证。非兼容环境请用回放。

## 再让模型做选择

```shell
python lab.py 14 --live --trace
python lab.py 28 --live --ask "退货需要满足哪些条件？"
python lab.py 30 --live
```

模型可能直接回答，选择不同的参数顺序，或同一轮要求多个调用。记录工具返回才能判断实际执行情况。模型 ID、显存、上下文长度和模板会影响实验，不要求复现同一段话。只对虚构数据使用 --trace。

## 可选的聊天界面

先用 [Open WebUI 官方安装指南](https://docs.openwebui.com/getting-started/quick-start/)准备界面。已经安装就不要重复安装。使用场景以同机运行、进程共享本机网络为例。

| 设置位置 | 示例值 | 用途 |
|---|---|---|
| Open WebUI 管理员的模型连接 | http://127.0.0.1:1234/v1 | 查询模型、发送聊天消息 |
| 管理员的工具连接器 | http://127.0.0.1:18767/mcp | 发现和执行 MCP 工具 |
| 第 24 课商品服务 | http://127.0.0.1:18768/products/MILK | 单独的模拟数据源 |

[第 21 课](../lessons/21.md)介绍点击顺序。完成第 22 课后可以把普通服务换为 `python server.py --http --extended`，重新获取工具清单。请只给自己的练习账号使用。

**容器或远程机器**　127.0.0.1 由发请求的进程解释。在容器内它常常指向容器本身。本机回环服务器未必能从容器连接。先运行同机命令行验证，按 [Open WebUI 官方 MCP 说明](https://docs.openwebui.com/features/tools/mcp/) 确认网络隔离与授权边界。不要直接把无认证的练习端口对外开放。
