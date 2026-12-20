# 从零学 MCP

**30 节中文动手课 · Python · 每节一个实验**

手里有 195 瓶牛奶，按仓库规则发出 8 箱，还剩多少？模型可以算乘法，却不知道这间仓库有多少库存、每箱装几瓶。到第 30 课，你会让程序查询数据、检索规则、调用工具，并给出可以逐项核对的答案。

[从第 0 课开始](guides/setup.md)　·　[直接看第一个客户端](first_client.py)　·　[连接本地模型](guides/model.md)　·　[排查问题](guides/help.md)

## 第一站

MCP 是 Model Context Protocol 的缩写，中文常称模型上下文协议。它规定应用如何发现和调用服务器提供的工具、读取资源、获取提示词。一个会调用 MCP 的小程序就能完成第一站，暂时用不到聊天模型。

已经准备好 Python 3.11 的读者，在仓库根目录运行以下命令。初次安装依赖需要联网。

**Windows · PowerShell**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe first_client.py
```

**macOS 或 Linux · 终端**

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python first_client.py
```

如果命令找不到，请看[环境准备](guides/setup.md)。看到 `12`、问候语和一条写作指令，第一站就跑通了。后续命令中的 `python` 指虚拟环境的解释器。Windows 也可在装好依赖后双击 `lesson.cmd` 输入课号。第 24 课需先启动课程自带的商品 API。

## 选一条练习路线

| 我现在想做什么 | 从哪里开始 | 如何分辨是否成功 |
|---|---|---|
| 第一次接触终端和 Python | [预备课](guides/setup.md) → [01](lessons/01.md) | 看懂 JSON 的参数和结果 |
| 没有显卡或模型账号 | [08](lessons/08.md) → [14](lessons/14.md) → [30](lessons/30.md) | 预写的调用计划由真实 MCP 工具执行 |
| 已有本机模型 | [配置模型](guides/model.md) → [09](lessons/09.md) → [21](lessons/21.md) | 看到模型请求、工具日志和最终答案 |
| 想把资料接进问答 | [22](lessons/22.md) → [26](lessons/26.md) → [28](lessons/28.md) | 能从引用回到原文 |

> **如何看待回放**　默认实验可在依赖安装后离线完成。回放事先写好工具选择与文字模板，实际通过 MCP 调用工具。带 `--live` 的实验才把选择交给本机模型。第 17、21 课的真实界面操作另外需要聊天应用。

## 读图识别角色

```mermaid
flowchart LR
    U[用户] --> H[宿主应用]
    H <-->|消息和工具描述| L[可选的本地模型]
    H --> C[MCP 客户端]
    C <-->|stdio 或 Streamable HTTP| S[课程服务端]
    S --> D[练习文档和库存数据]
```

## 课程目录

### 1　写出第一个 MCP 工具

- [01　一个请求走过哪几步](lessons/01.md)
- [02　从普通函数到可发现的工具](lessons/02.md)
- [03　把名字放进资源地址](lessons/03.md)
- [04　让提示词换一种语气](lessons/04.md)
- [05　亲手注册 multiply](lessons/05.md)
- [06　同一个服务器提供多个工具](lessons/06.md)
- [07　从清单里选一个工具执行](lessons/07.md)

### 2　观察模型与工具协作

- [08　先当一次模型](lessons/08.md)
- [09　把 MCP 工具交给本地模型](lessons/09.md)
- [10　故意问一道缺少工具的题](lessons/10.md)
- [11　改一条规则，比较两次回答](lessons/11.md)
- [12　一个请求解决不了时](lessons/12.md)
- [13　定位缺失的第二步](lessons/13.md)
- [14　完成一次多轮工具循环](lessons/14.md)
- [15　在 messages 中找回上轮结果](lessons/15.md)
- [16　配对请求与结果](lessons/16.md)

### 3　连到聊天应用

- [17　会话、存储与检索](lessons/17.md)
- [18　给 Host、Client、Server 分工](lessons/18.md)
- [19　stdio 的两条输出通道](lessons/19.md)
- [20　用 HTTP 连接同一份工具](lessons/20.md)
- [21　让聊天界面调用你的工具](lessons/21.md)

### 4　查询文件、接口和数据库

- [22　列出文件夹第一层](lessons/22.md)
- [23　受限地读取文档](lessons/23.md)
- [24　让工具调用另一个 HTTP API](lessons/24.md)
- [25　把数据库查询包装成工具](lessons/25.md)

### 5　让回答有资料依据

- [26　先做好检索，再讨论生成](lessons/26.md)
- [27　把检索结果带回客户端](lessons/27.md)
- [28　让模型决定何时检索](lessons/28.md)

### 6　完成库存助手

- [29　让程序拒绝不合适的请求](lessons/29.md)
- [30　毕业项目：带依据的库存助手](lessons/30.md)

## 参考代码怎么读

- 从 [quickstart.py](quickstart.py) 和 [first_client.py](first_client.py) 开始。第 5～7 课在这两个文件中动手写代码。
- [server.py](server.py) 是另一套完整参考实现。普通模式仅提供两种运算，`--extended` 才注册练习数据工具。
- [lab.py](lab.py) 选择练习，调用 [agent.py](agent.py) 管理多轮消息。[knowledge.py](knowledge.py) 和 [inventory.py](inventory.py) 提供虚构资料。
- 可在根目录运行 `python -m unittest discover -s tests -v`。测试会在本机临时启动商品接口，使用系统分配的端口，无需模型。

本项目使用 [MCP Python SDK 2.3.0](https://pypi.org/project/mcp/2.3.0/)。练习数据均为虚构。只在自己的本机练习，HTTP 示例没有设置身份验证。请勿将私人文档、凭据或聊天记录加入仓库。

[官方 MCP 架构](https://modelcontextprotocol.io/docs/learn/architecture) · [Python SDK](https://github.com/modelcontextprotocol/python-sdk) · [LM Studio 工具调用](https://lmstudio.ai/docs/developer/openai-compat/tools) · [Open WebUI 接入 MCP](https://docs.openwebui.com/features/tools/mcp/)
