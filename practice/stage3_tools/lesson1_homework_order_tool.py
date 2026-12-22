# ============================================================
# 阶段 3 第 1 课作业：给 ShopMate 接上真实「查订单」工具（Tool Use）
# 运行方式：uv run practice/stage3_tools/lesson1_homework_order_tool.py
# 对照例题：跟练里的「星云咖啡店饮品查询助手」（例子 3），结构一模一样
# ============================================================
#
# 【场景】
# 整个阶段 2 里，ShopMate 都只能客气地说"抱歉，我暂时查不了真实订单"。
# 今天它终于要"长出手脚"了！
# 我们要把阶段 1 写过的 data/orders.json 变成工具，交给 ShopMate 使用：
#   - 客户随便打招呼 → 模型自己直接回答，不调用工具
#   - 客户问某个订单 → 模型递出工具申请单 → Python 真正去读 data/orders.json 查数据
#                     → 把真实结果交差给模型 → 模型用自然语言回复客户
#   - 客户问不存在的订单 → 工具如实返回未找到 → 模型提醒客户核对订单号，绝不瞎编
#
# ------------------------------------------------------------
# 【数据参考】data/orders.json 里共有 4 个真实订单（阶段 1 用过同一个文件）：
#
#   订单号        客户    状态     商品                              总金额
#   SO20261101   C1001   已签收   降噪蓝牙耳机 Pro 2 ×1             89.0 USD
#   SO20261115   C1001   运输中   20000mAh 快充移动电源 ×2          71.0 USD
#   SO20261120   C1002   已付款   智能手表 S3 ×1                    129.0 EUR
#   SO20261003   C1003   已签收   65W 氮化镓充电器 ×1、Type-C 数据线 ×2   5960.0 JPY
#
# ------------------------------------------------------------
# 【分步任务】（每一步都能在孪生例题「例子 3」里找到对应写法）
#
# 第 1 步：导入、读取配置、写系统提示词、读取订单数据并写本地工具函数
#   - 导入：os、json、anthropic、from dotenv import load_dotenv
#   - 加载配置：
#       load_dotenv(override=True)
#       MODEL = os.getenv("SHOPMATE_MODEL", "claude-haiku-5-5")
#       client = anthropic.Anthropic()
#   - 用三引号 """...""" 定义 SYSTEM_PROMPT（ShopMate 客服设定，注意规则要更新啦）：
#       ① 身份：你是跨境电商平台 ShopMate 的售后客服
#       ② 语气：礼貌、简洁、用中文回答
#       ③ 规则：客户询问订单状态、商品明细或金额时，必须调用 get_order 工具查询，
#               绝对不要自己编造；如果工具返回未找到，如实告知客户并请其核对订单号；
#               不擅自承诺退款
#   - 用阶段 1 学过的 with open("data/orders.json", encoding="utf-8") as f:
#     和 json.load(f) 把订单数据读成全局字典 ORDERS
#   - 写本地查询函数 get_order(order_id)：
#       ① 如果 order_id in ORDERS：
#            用 json.dumps(ORDERS[order_id], ensure_ascii=False) 返回 JSON 字符串
#       ② 否则：
#            返回 f"未找到订单：{order_id}"
#   - 对应例题：例子 3 的第 1 段（DRINKS 换成读文件 ORDERS，query_drink 换成 get_order）
#
# 第 2 步：定义工具菜单 TOOLS（递给大模型看）
#   - TOOLS 是一个列表，里面放 1 个工具字典：
#       "name": "get_order"
#       "description": 说清楚用途和触发时机（根据订单号查询真实订单的状态、商品明细、
#                      总金额和币种；当客户询问某个订单的状态、买了什么或花了多少钱时使用）
#       "input_schema":
#         "type": "object"
#         "properties":
#           "order_id":
#             "type": "string"
#             "description": "订单号，例如：SO20261101、SO20261115"
#         "required": ["order_id"]
#   - 对应例题：例子 3 的第 2 段 COFFEE_TOOLS
#
# 第 3 步：写辅助函数 extract_text(response) 和核心函数 ask_with_tools(user_text)
#   - extract_text(response)：
#       遍历 response.content，遇到 block.type == "text" 就 return block.text，
#       兜底返回 "（模型没有返回文字）"
#   - ask_with_tools(user_text)：
#       ① 准备病历本：messages = [{"role": "user", "content": user_text}]
#       ② 第 1 次调用 client.messages.create(...)：
#            传入 model=MODEL、max_tokens=16000、system=SYSTEM_PROMPT、
#            tools=TOOLS、messages=messages
#       ③ 如果 response.stop_reason != "tool_use"：
#            说明模型不需要调工具，直接 return extract_text(response)
#       ④ 否则（模型递出了工具申请单，走后两步）：
#            - 先把模型刚才的回复原样存进病历本：
#                messages.append({"role": "assistant", "content": response.content})
#            - 遍历 response.content：
#                如果 block.type == "tool_use" and block.name == "get_order"：
#                  取出参数：order_id = block.input["order_id"]
#                  调用本地函数：result = get_order(order_id)
#                  打印一行调试日志方便观察：
#                    print(f"  [调用工具] get_order({order_id}) -> {result}")
#                  把交差单 tool_result 放进 messages（role 为 "user"，
#                  content 是包含 type="tool_result"、tool_use_id=block.id、
#                  content=result 的单元素列表）
#            - 第 2 次调用 client.messages.create(...)：
#                同样传入 model、max_tokens、system、tools、messages
#            - return extract_text(final_response)
#   - 对应例题：例子 3 的第 3 段
#
# 第 4 步：写主程序（放在 if __name__ == "__main__": 下面）
#   - 准备列表 test_questions，放下面 3 个典型问题：
#       1. "你好，你是谁？能帮我做什么？"
#       2. "帮我查一下订单 SO20261115 现在什么状态，里面买了什么？"
#       3. "帮我查一下订单 SO999999 的物流情况。"
#   - 用 for 遍历 test_questions，每个问题：
#       先打印 f"客户：{q}"
#       用 try / except / else 调用 ask_with_tools(q)：
#         anthropic.AuthenticationError → 打印 "Key 不对，检查 .env 里的 ANTHROPIC_API_KEY"
#         anthropic.APIConnectionError  → 打印 "连不上，检查网络和 ANTHROPIC_BASE_URL"
#         anthropic.APIStatusError as e → 打印 f"请求出错，状态码 {e.status_code}：{e.message}"
#         没出错（else）                → 打印 f"ShopMate：{answer}"
#       最后打印 "---"
#   - 对应例题：例子 3 的第 4 段（加上阶段 2 用熟的 try/except 异常处理）
#
# ------------------------------------------------------------
# 【预期输出】
# 满足下面 3 个观察点就算对（大模型措辞每次略有不同，数据必须完全准确）：
#
#   客户：你好，你是谁？能帮我做什么？
#   ShopMate：您好！我是跨境电商平台 ShopMate 的售后客服……   ← 没有 [调用工具] 日志！
#   ---
#   客户：帮我查一下订单 SO20261115 现在什么状态，里面买了什么？
#     [调用工具] get_order(SO20261115) -> {"customer_id": "C1001", "status": "运输中", ...}
#   ShopMate：您的订单 SO20261115 目前状态为「运输中」，包含 2 件「20000mAh 快充移动电源」，总金额 71.0 USD……
#   ---
#   客户：帮我查一下订单 SO999999 的物流情况。
#     [调用工具] get_order(SO999999) -> 未找到订单：SO999999
#   ShopMate：抱歉，系统里没有查到订单 SO999999，请您核对一下订单号是否有误……
#   ---
#
# ------------------------------------------------------------
# 【加分项】（做完基础部分再选做）
#   1. 防越权查订单（把阶段 1 第 2 课的防越权逻辑接进 Agent 工具！）：
#      - 定义当前登录客户：CURRENT_CUSTOMER = "C1001"
#      - 在 get_order(order_id) 里多加一层检查：
#          查到订单后，如果 ORDERS[order_id]["customer_id"] != CURRENT_CUSTOMER，
#          也返回 f"未找到订单：{order_id}"（既拒绝泄露别人订单，也不暴露订单号是否存在）。
#      - 在 test_questions 里加一句："帮我查一下订单 SO20261120"（这是 C1002 的订单），
#        确认 ShopMate 不会把 C1002 的智能手表信息泄露出来。
#      - 思考：为什么是 Python 代码自己拿着 CURRENT_CUSTOMER 校验，而不是让大模型去问客户"你是谁"？
#
#   2. 在主程序下面加上终端实时提问（while True + input().strip()）：
#      - 空输入 "" → continue；输入 "退出" → break
#      - 试试在终端里亲手查 SO20261003（2 件商品、JPY 币种），看看模型怎么汇总多件商品！
#
# ------------------------------------------------------------
# 【思考题】写完代码后回答：
#   1. 在 ask_with_tools 里，为什么第 2 次调用大模型前，必须先把第 1 次模型返回的
#      response.content（role: "assistant"）也 append 进 messages，而不能只传用户问题和 tool_result？
#      我的回答：大模型是无状态的，每次调用都会"失忆"。第 2 次调用时不仅要让它知道对话内容、分清是谁说的话，
#               更关键的是必须保留它第 1 次递出的工具申请单（含 tool_use.id 和参数），模型才知道这份 tool_result
#               是在回答哪次请求；同时 Anthropic API 会严格校验，tool_result 的 tool_use_id 必须和紧邻上一条
#               assistant 消息里的 tool_use.id 一一对应，否则直接报 400 错误。
#
#   2. 在 get_order(order_id) 里，为什么查到订单后要用 json.dumps(ORDERS[order_id], ensure_ascii=False)
#      转成字符串，而不是直接 return ORDERS[order_id]？如果去掉 ensure_ascii=False 会发生什么？
#      我的回答：Anthropic API 要求 tool_result 里的 content 必须是字符串（str），不能直接塞 Python 字典（dict），
#               所以要用 json.dumps 把字典转成 JSON 格式的字符串；如果去掉 ensure_ascii=False（默认 True），
#               中文会被转义成 \u8fd0\u8f93\u4e2d 这类 Unicode 编码，人看日志很难读，而且会白白多占 token。
#
# ------------------------------------------------------------
# 【自查清单】交给导师 review 前，自己先打勾：
#   [ ] 在项目根目录用 uv run practice/stage3_tools/lesson1_homework_order_tool.py 能跑通
#   [ ] 第 1 题没有打印 [调用工具]，模型直接文字回复
#   [ ] 第 2 题打印了 [调用工具] 日志，且回复里的状态（运输中）、商品（20000mAh 快充移动电源 ×2）、金额（71.0 USD）完全准确
#   [ ] 第 3 题打印了 [调用工具] 日志且返回"未找到订单"，模型如实告知没有瞎编
#   [ ] 注释规范：块注释写在代码上面，行内注释和代码之间空 2 格
#   [ ] 代码里没有真的 API Key，git status 看不到 .env
#   [ ] 两道思考题都写了回答
#
# ============================================================

# 第 1 步：导入、读取配置、写系统提示词、读取订单数据并写本地工具函数
import os
import json
import anthropic
from dotenv import load_dotenv

load_dotenv(override=True)
MODEL = os.getenv("SHOPMATE_MODEL", "claude-haiku-5-5")
client = anthropic.Anthropic()

SYSTEM_PROMPT = """
1.身份：你是跨境电商平台 ShopMate 的售后客服.
2.语气：礼貌、简洁、用中文回答
3.规则：客户询问订单状态、商品明细或金额时，必须调用 get_order 工具查询，绝对不要自己编造；如果工具返回未找到，如实告知客户并请其核对订单号；不擅自承诺退款
"""

with open("data/orders.json", encoding="utf-8") as f:
    ORDERS = json.load(f)

CURRENT_CUSTOMER = "C1001"


def get_order(order_id):
    if order_id in ORDERS:
        if ORDERS[order_id]["customer_id"] != CURRENT_CUSTOMER:
            return f"未找到订单: {order_id}"
        return json.dumps(ORDERS[order_id], ensure_ascii=False)
    return f"未找到订单: {order_id}"


# 第 2 步：定义工具菜单 TOOLS（递给大模型看）
TOOLS = [
    {
        "name": "get_order",
        "description": "根据订单号查询真实订单的状态、商品明细、总金额和币种；当客户询问某个订单的状态、买了什么或花了多少钱时使用.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "订单号, 例如: SO20261101、SO20261115",
                }
            },
            "required": ["order_id"],
        },
    }
]


# 第 3 步：写辅助函数 extract_text(response) 和核心函数 ask_with_tools(user_text)
def extract_text(response):
    for block in response.content:
        if block.type == "text":
            return block.text
    return " (模型没有返回文字)"


def ask_with_tools(user_text):
    messages = [{"role": "user", "content": user_text}]

    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        tools=TOOLS,
        messages=messages,
    )

    # 情况 A：模型觉得不需要调工具，直接返回它的文字回复
    if response.stop_reason != "tool_use":
        return extract_text(response)

    # 情况 B：模型递出了工具申请单，走后两步
    messages.append({"role": "assistant", "content": response.content})

    for block in response.content:
        if block.type == "tool_use" and block.name == "get_order":
            order_id = block.input["order_id"]
            result = get_order(order_id)
            print(f" [调用工具] get_order({order_id}) -> {result}")

            messages.append(
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                        }
                    ],
                }
            )

    # 第 2 次调用：带着工具查到的真实结果，让模型组织最终回复
    final_response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        tools=TOOLS,
        messages=messages,
    )
    return extract_text(final_response)


# 第 4 步：写主程序
if __name__ == "__main__":
    test_questions = [
        "你好，你是谁？能帮我做什么？",
        "帮我查一下订单 SO20261115 现在什么状态，里面买了什么？",
        "帮我查一下订单 SO999999 的物流情况。",
        "帮我查一下订单 SO20261120",
    ]

    for q in test_questions:
        print(f"客户: {q}")
        try:
            answer = ask_with_tools(q)
        except anthropic.AuthenticationError:
            print("Key 不对,检查 .env 里的ANTHROPIC_API_KEY")
        except anthropic.APIConnectionError:
            print("连不上, 检查网络和 ANTHROPIC_BASE_URL)")
        except anthropic.APIStatusError as e:
            print(f"请求出错, 状态码 {e.status_code}: {e.message}")
        else:
            print(f"ShopMate: {answer}")
        print("---")
        print()

    print("\n=== 开始实时对话 (输入 退出 结束) ===")
    while True:
        print()
        user_text = input("客户:").strip()
        if user_text == "":
            continue

        if user_text == "退出":
            print("再见!")
            break
        answer = ask_with_tools(user_text)
        print(f"ShopMate: {answer}")
        print("-----")
