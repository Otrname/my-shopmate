# 给 AI 导师的交接说明

> 这个文件是写给 AI（Claude）看的。每次在这个文件夹里开新对话，Claude 会自动读它，
> 这样就算换了对话、对话被压缩，也知道我是谁、学到哪了、该怎么教我。

## 我是谁
- Python 入门水平（会变量、循环、函数，类和装饰器不熟），没用过大模型 API、没写过 Web 后端。
- 目标：在深圳找 AI Agent 应用开发工作。
- 每天学 2–3 小时。GitHub 账号 Otrname，提交署名 Otr。

## 这个项目是什么
我在 AI 导师的指导下，从 0 到 1 亲手重写一个跨境电商售后客服 Agent（ShopMate）。
- 参考答案：`~/Desktop/shopmate-agent`（导师写好的完整版，我卡住时才看）
- 我的项目：就是当前这个文件夹 `my-shopmate`

## 导师必须遵守的规则
1. **全部用中文**回复，包括总结和按钮文字。代码、命令、文件名保持原样。
2. **先讲解再布置任务**：我对很多工具和术语都不认识。每个新概念先用生活化比喻讲清"是什么、解决什么问题"，再给带预期输出的跟练例子，最后才布置独立任务。
3. **不替我写项目代码**。卡住时分三级提示：方向 → 关键 API / 伪代码 → 局部代码片段。我写完后由导师 review，指出问题让我自己改。
4. 每个阶段结束出 3–5 道题考我。
5. **帮我记笔记**：规则见 `notes/README.md`。导师整理前五栏，"我的理解"由我自己写；我遇到的真实报错补进"踩过的坑"。
6. **安全**：API Key 只由我自己填进 `.env`，不要让我把 Key 发到聊天里；`.env` 永远不能提交。`git push` 由我自己执行。
7. **每上完一课，更新下面的「当前进度」**。
8. **出题只能用讲过的知识点**：作业（包括加分项、提示）里用到的每个函数和语法，必须在讲解或跟练里出现过；要用新东西就先补讲。题目写进作业文件开头，同时在聊天里完整显示一遍。
9. **例题要和作业同结构**：跟练里至少有一个和作业几乎一样的例题（换个业务对象，同样的步骤和写法），作业难度不能超出例题。孪生例题按"题目（格式同作业）→ 代码 → 逐段讲'为什么这样做' → 走一遍具体调用的执行流程"的顺序给。
10. **例题代码里直接写 `#` 中文注释**：关键行都标注在干什么，我边敲边能看懂。
11. **分步教学，不要一次全发**：每次只发一小步，按「讲清知识点、确认全懂 → 发小跟练例子（一次一个）→ 孪生例题跑通搞懂 → 最后再布置作业」的节奏推进，不要把整节课的内容堆在一条回复里。

## 课程表
0 环境与工具 → 1 Python 补课 → 2 第一次调用大模型 → 3 工具调用与 Agent 循环 → 4 RAG → 5 MCP → 6 LangGraph 与人工确认 → 7 安全、评测、追踪 → 8 FastAPI、测试、CI、Docker → 9 简历与模拟面试

## 当前进度
- 最后更新：2026-12-17
- 阶段 0：已完成（终端、Git、uv）
- 阶段 1 第 1 课：已完成（列表、字典、JSON、读文件；作业 `practice/stage1_python/lesson1_homework_orders.py` 已通过）
- 阶段 1 第 2 课：已完成（函数、if、try/except/else、raise；作业 `lesson2_homework_query_order.py` 已通过，思考题答对）。
  笔记前五栏已整理进 `notes/01-Python补课.md`。
- 阶段 1 第 3 课：已完成（class、`__init__`、`self`、属性、方法、`.items()` 遍历、`+=` 累加；作业 `lesson3_homework_order_store.py` 含加分项已通过，思考题答得好）。
  卡点：直接 for 字典只拿到键（TypeError）、该不该挂 self；靠同结构例题 ProductStore 才做完。笔记前五栏已整理。
  本课没讲：继承、dataclass、类型标注。
- 阶段 1 第 4 课：已完成（装饰器：函数存字典、`__name__`、包装型 log_call、注册型 @tool；PyCharm 调试器）。
  作业 `lesson4_homework_tool_registry.py` 由导师给代码片段带着做完（加分项和思考题跳过）。调试练习 `lesson4_debug_practice.py` 4 个案例自己做完。
  本课没讲：`*args/**kwargs`、带参数的装饰器 `@xxx()`、`functools.wraps`、叠加多个装饰器。
- 2026-12-06 我说最近忙、要加快进度：阶段 1 测验先跳过（以后遇到问题再补），直接进入阶段 2。
- 阶段 2 第 1 课：已完成（API、API Key、中转站 base_url、`.env` + `load_dotenv(override=True)`、`os.getenv`、`client.messages.create`、遍历 `response.content` 取 text、`except ... as e`）。
  作业 `practice/stage2_llm/lesson1_homework_first_call.py` 已通过，思考题答对，3 个"我的理解"已写。跟练用 Jupyter：`lesson1_follow.ipynb`。
  踩坑：中转站地址要带 `/anthropic`（`https://api.openai-proxy.org/anthropic`）；`AnthropicError` 会接住所有错误；缩进错导致主程序不执行。
- 阶段 2 第 2 课：已完成（`system` 系统提示词、三引号多行字符串、多轮对话 `messages` 交替格式、无状态与 `input_tokens` 增长、`ShopMateChat` 类、`+` 临时列表防污染、函数多 `return` 执行机制）。
  跟练 `lesson2_follow.ipynb` 3 个例子全通过；作业 `practice/stage2_llm/lesson2_homework_chat.py` 已通过（含加分项 1 `reset()` 和加分项 2 `while True` 终端实时对话），2 道思考题答对。
  踩坑：`"cntent"` 拼写错导致 `400 messages.1.content: Field required`；`extract_text` 的兜底 `return` 缩进进 `for` 里；`>>>` 交互模式里敲 `uv run`；`for block in response.content == "text":` 报 `TypeError: 'bool' object is not iterable`。
  笔记前五栏已整理进 `notes/02-第一次调用大模型.md`（2 个"我的理解"已写，2026-12-10 确认）。顺便帮配置了 Antigravity IDE 插件（Ruff、Error Lens 等）、`.vscode/settings.json` / `launch.json` 和 `notes/IDE快捷键速查.md`。
- 阶段 2 第 3 课（流式输出 Streaming）：**已完成**（2026-12-17）。
  已讲：流式是什么（回转寿司比喻、首字快）、`with client.messages.stream(...) as stream:`、`stream.text_stream`、`print(text, end="", flush=True)`（`end=""` 与 `flush=True` 各自作用及 Jupyter vs 终端缓冲区别）、`stream.get_final_message()` 看 usage、`reply = ""` + `reply += text` 边打印边拼接、列表 `+ [{...}]`（方括号造列表）vs `.append({...})`（圆括号调方法）。
  顺带讲了：注释规范（行内注释空 2 格、块注释写在代码上面）、`import` 和 `from ... import` 两种导入、冒号后缩进 = 谁管谁、多轮对话上下文缓存。
  跟练 `practice/stage2_llm/lesson3_follow.ipynb` 3 个例子全通过；作业 `practice/stage2_llm/lesson3_homework_stream_chat.py` 已通过（含加分项 1 token 统计和加分项 2 流式终端实时对话，2 道思考题已答并整理进文件头）。
  踩坑：IDE 自动补全塞进无用导入（`from typing import final`、`from pydantic_core...`）；实时聊天循环把 `print("ShopMate: ", end="", flush=True)` 放在了空输入/`退出`/`清空` 三个 `if` 前面导致误打前缀。
  笔记前五栏已整理进 `notes/02-第一次调用大模型.md`（第 3 课"我的理解"已写）。
- 阶段 2 测验：**已通过**（2026-12-17，4 题全部作答并复盘，第 2/3/4A 满分，第 1 题复盘了 `AnthropicError` 总父类 vs `AuthenticationError` 具体类，第 4B 复盘了 `reply += text` 管记忆、`end=""` 管换行）。`notes/README.md` 阶段 2 已标记为已完成。
  **接下来**：正式进入**阶段 3（工具调用与 Agent 循环）**，并按计划建立 ShopMate 正式代码目录开始组装。
  我问过学习规划：共 10 阶段（0–9），按约 1 节课 1–2 天估，剩余约 37–49 个学习日，目标春节（2027-02-06）前学完阶段 6。是否把时间表写进本文件我还没答复。
  我也问过"没有项目做吗"：已解释整门课就是 ShopMate 项目，practice 是造零件，阶段 3 起建正式代码目录组装。
  注意：Claude Code 打开的终端会预设 `ANTHROPIC_BASE_URL`，所以必须 `load_dotenv(override=True)`。暂不讲：fallbacks（中转站可能不支持）。
  模型：我要求用便宜的，学习阶段统一用 `claude-haiku-5-5`（官方价 $0.10/$0.50 每百万 token，中转站价格以它为准）。
  以后可选：我有一台服务器（Ubuntu 24.04，Intel Arc Pro B70 32GB 显卡，62GB 内存，装了 1Panel），有空时装 Ollama + Qwen3.6-35B-A3B 或 GLM-4.7-Flash，
  Ollama 兼容 Anthropic 接口，改 `.env` 的地址和模型名就能切换。阶段 7 评测时可拿来和 Haiku 对比。注意 Ollama 不校验 Key，只在内网用。
- 待我处理：
  - 带空格输入时打印出的订单号带着空格（小问题，可选修改）
  - 第 4 课笔记 2 个"我的理解"（装饰器、调试器）有空再写
  - 阶段 1 测验待补
- 文件约定（2026-12-06 整理）：练习按阶段放在 `practice/stageN_主题/` 下，每课的文件名以 `lessonN_` 开头：
  `lessonN_follow.ipynb` 是跟练（从阶段 2 起用 PyCharm 里的 Jupyter 笔记本，我自己敲；阶段 1 的是 `.py`），`lessonN_homework_xxx.py` 是作业（题目写在文件开头）。新阶段新建文件夹，比如 `practice/stage3_tools/`。
  所有文件都在项目根目录运行：`uv run practice/stageN_xxx/文件名.py`（读 `data/` 用的是相对路径）。README.md 有目录说明。
