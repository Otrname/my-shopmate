# 阶段 3：工具调用与 Agent 循环

## 总览：用户、Python 代码、本地函数、大模型如何配合（时序图）

```mermaid
sequenceDiagram
    actor U as 用户
    participant P as Python 代码（门外助理）
    participant F as 本地函数 / 数据（如查天气、查订单）
    participant M as 大模型（小黑屋顾问）

    U->>P: 1. 提问："深圳今天天气怎么样？"
    P->>M: 2. 发问题（messages）+ 递菜单（tools 列表）

    alt 大模型判断：需要用工具
        M-->>P: 3. 返回工具申请单（stop_reason = "tool_use"）<br/>block.type = "tool_use", name = "get_weather", input = {"city": "深圳"}
        P->>F: 4. Python 真正调用本地函数 get_weather("深圳")
        F-->>P: 5. 返回真实数据："晴，26°C，微风"
        P->>M: 6. 把「申请单 + 真实结果（tool_result）」一起再发一次给大模型
        M-->>P: 7. 大模型看完真实数据，组织成自然语言回复（stop_reason = "end_turn"）<br/>block.type = "text"
        P-->>U: 8. 把最终回复显示给用户
    else 大模型判断：不需要用工具（比如 "你好，你是谁？"）
        M-->>P: 直接返回文字回复（stop_reason = "end_turn"）<br/>block.type = "text"
        P-->>U: 直接显示给用户
    end
```

> **核心 3 句话**：
> 1. **用户和大模型从不直接见面**：中间永远是 Python 代码传话。
> 2. **大模型和本地数据也从不直接见面**：大模型只负责“动脑子”（判断要不要用工具、抠参数、最后组织人话），Python 代码负责“动手干活”（真去调函数/查文件）。
> 3. **完整调一次工具 = 调两次大模型 API**：第 1 次拿“申请单”（`tool_use`），第 2 次交“交差单”（`tool_result`）换回“最终人话”（`text`）。

---

## 第 1 课：给大模型配工具（Tool Use）

### 1. Tool Use 四步接力与 `tools` 菜单

**是什么**：把本地函数的名字、用途和参数说明书写成列表（`tools`）传给大模型，让大模型在需要查外部数据时先返回“工具申请单”，由 Python 真正执行函数，再把真实结果送回给大模型生成最终回复。

**解决什么问题**：大模型关在“小黑屋”里，查不到你的本地文件、数据库、实时天气或真实订单。直接问它，它要么说查不了，要么胡编乱造；配了工具后，它就能依托真实数据准确回答。

**比喻**：大模型是“小黑屋里的聪明顾问”，Python 代码是“门外跑腿助理”，`tools` 是递进门缝的“办事菜单”。顾问只动脑子填申请单和组织人话，跑腿助理负责动手查系统、把结果递回去。

**常用代码**
```python
TOOLS = [
    {
        "name": "get_order",  # 工具名字（英文标识符）
        "description": "根据订单号查询真实订单的状态、商品明细、总金额和币种。当客户询问订单信息时使用。",
        "input_schema": {  # 参数说明书（固定 JSON Schema 写法）
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "订单号，例如：SO20261101、SO20261115",
                }
            },
            "required": ["order_id"],  # 必填参数列表
        },
    }
]

response = client.messages.create(
    model=MODEL,
    max_tokens=16000,
    system=SYSTEM_PROMPT,
    tools=TOOLS,  # 把菜单一起递给大模型
    messages=messages,
)
```

**踩过的坑**：
- `TOOLS` 里的 `"description"` 顺手把题目提示词（“说清楚用途和触发时机……”）一起拷了进去。`description` 是直接喂给大模型看的，必须只写干净、清晰的业务用途和触发时机。
- 模型兜底默认值写成了 `os.getenv("SHOPMATE_MODEL", "claude-opus-4-5")`。平时读 `.env` 不会报错，但一旦 `.env` 漏配就会兜底到昂贵的 Opus，学习阶段兜底值也要统一写成 `"claude-haiku-5-5"`。

**我的理解**：大模型相当于大脑,TOOl相当于它的手,它的大脑不直接接触任何实质性的东西,都是靠Python代码去取用交给大脑(大模型)处理,tools就是菜单

---

### 2. 工具申请单（`tool_use`）与交差单（`tool_result`）

**是什么**：第 1 次调用模型若需要查工具，外层 `response.stop_reason` 为 `"tool_use"`，里层 `response.content` 会包含 `block.type == "tool_use"` 的申请单（带 `block.id`、`block.name`、`block.input`）；Python 查完后，要按固定格式打包 `tool_result`（交差单），连同申请单一起发回第 2 次调用。

**解决什么问题**：让无状态的大模型准确衔接两次 API 调用——它既看得到自己上一轮提交了哪份申请单，也能凭 `tool_use_id` 把返回的真实数据一一对上号。

**比喻**：顾问填的“盖章申请单”上有流水号（`block.id`）；助理办完事必须把原申请单和写着同一个流水号（`tool_use_id`）的“回执单”订在一起递回去，否则柜台直接拒收（报 400）。

**常用代码**
```python
# 不需要调工具，直接返回文字
if response.stop_reason != "tool_use":
    return extract_text(response)

# 1. 先把模型刚才的申请单原样存进病历本（不能省！）
messages.append({"role": "assistant", "content": response.content})

# 2. 遍历找申请单，执行本地函数并打包交差单
for block in response.content:
    if block.type == "tool_use" and block.name == "get_order":
        order_id = block.input["order_id"]  # 对象用点号 . ，字典用方括号 []
        result = get_order(order_id)

        messages.append(
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,  # 对上申请单编号
                        "content": result,  # 必须是字符串！
                    }
                ],
            }
        )

# 3. 第 2 次调用大模型：带着真实结果生成最终回复
final_response = client.messages.create(
    model=MODEL,
    max_tokens=16000,
    system=SYSTEM_PROMPT,
    tools=TOOLS,
    messages=messages,
)
```

**踩过的坑**：
- 容易混淆对象属性和字典取值：`block.input` 是对象属性用点号 `.`，但 `block.input` 里面是字典，取参数要用方括号 `block.input["order_id"]`。
- 容易漏掉 `messages.append({"role": "assistant", "content": response.content})`：没把申请单留底，第 2 次调用时 `tool_result` 对不上 `tool_use_id` 会直接报错。

**我的理解**：API 协议强制对暗号：每份 tool_result 里的 tool_use_id，必须在紧邻上一条 assistant 消息里找到一模一样的 tool_use.id，不然 API 会直接拒收报 400 错误。让无状态的大模型准确衔接两次 API 调用

---

### 3. 本地工具函数写法（`json.dumps` + 提前 `return` + 防越权）

**是什么**：给大模型调用的本地 Python 函数要保证**所有分支都返回字符串**：查到字典数据用 `json.dumps(..., ensure_ascii=False)` 转成字符串，查不到或越权时返回清晰的文字提示；身份校验（如 `CURRENT_CUSTOMER`）由 Python 代码硬性把关。

**解决什么问题**：① 满足 `tool_result.content` 必须是字符串的要求，同时保留中文可读性、省 token；② 防止任何分支漏返回变成 `None`；③ 防止用户通过话术套出别人的订单（身份不能问大模型，必须由系统后端校验）。

**比喻**：银行柜员查账——系统直接按你刷卡登录的身份（`CURRENT_CUSTOMER`）锁死权限，绝不会只听你口头说“我是 C1002”就把别人的账单打印给你；并且不管查没查到，都要递出一张写着字的白纸条（字符串），不能递一张空气（`None`）。

**常用代码**
```python
CURRENT_CUSTOMER = "C1001"


def get_order(order_id):
    if order_id in ORDERS:
        if ORDERS[order_id]["customer_id"] != CURRENT_CUSTOMER:
            return f"未找到订单: {order_id}"  # 防越权，且不暴露订单是否存在
        return json.dumps(ORDERS[order_id], ensure_ascii=False)  # 字典转中文 JSON 字符串
    return f"未找到订单: {order_id}"  # 兜底必须留着，防止返回 None
```

**踩过的坑**：
- 在 `if order_id in ORDERS:` 里写了 `json.dumps(ORDERS[order_id])`，**忘了写 `return`**（还漏了 `ensure_ascii=False`），导致算完字符串被扔掉，程序继续往下执行，永远返回 `"未找到订单"`。
- 后来加防越权逻辑时，不小心把最外层兜底的 `return f"未找到订单: {order_id}"` 删掉了，导致查根本不存在的订单（如 `SO999999`）时函数返回 `None`。
- 写 `json.dumps` 不加 `ensure_ascii=False` 时，中文会被转成 `\u8fd0\u8f93\u4e2d` 这种 Unicode 转义字符，日志难读且多占 token。

**我的理解**：在字典外面加上引号,给字典转化为一个整体字符串,就可以把这个内容上传到适用json,不适合字典的地方,后面ensure_ascii=False是为了防止中文乱码,不仅难读,还会白白浪费更多的token,在写函数的时候要考虑发生的多种情况,如果有结果没接到返回的就是None