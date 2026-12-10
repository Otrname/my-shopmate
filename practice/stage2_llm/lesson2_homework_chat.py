# ============================================================
# 阶段 2 第 2 课作业：让 ShopMate 记住身份和上下文（系统提示词 + 多轮对话）
# 运行方式：uv run practice/stage2_llm/lesson2_homework_chat.py
# 对照例题：跟练里的「星云咖啡店店员 CoffeeChat」（例子 3），结构一模一样
# ============================================================
#
# 【场景】
# 第 1 课里，ShopMate 有两个大问题：
#   1. 问它"你是谁"，它说自己是 Claude，不知道自己是 ShopMate 客服；
#   2. 每次提问都是独立的一次请求，它完全不记得客户上一句说过什么。
# 这节课我们写一个 ShopMateChat 类，用系统提示词定好它的身份和红线，
# 再用 self.history 帮它记住整段对话，让它真正像一个靠谱的售后客服。
#
# ------------------------------------------------------------
# 【准备】（做作业之前先完成）
#   1. 跟练笔记本 practice/stage2_llm/lesson2_follow.ipynb 里的例子 1、2、3 都亲手敲完并跑通
#   2. .env 文件配置正常（和第 1 课一样，不要改动提交）
#
# ------------------------------------------------------------
# 【分步任务】（每一步都能在孪生例题 CoffeeChat 里找到对应写法）
#
# 第 1 步：导入、读取配置、写系统提示词
#   - import os、import anthropic、from dotenv import load_dotenv
#   - load_dotenv(override=True)
#   - MODEL = os.getenv("SHOPMATE_MODEL", "claude-haiku-5-5")
#   - client = anthropic.Anthropic()
#   - 用三引号 """...""" 定义 SYSTEM_PROMPT，至少写清楚 3 件事：
#       ① 身份：你是跨境电商平台 ShopMate 的售后客服
#       ② 语气：礼貌、简洁、有耐心，用中文回复
#       ③ 红线：你目前还无法查询真实订单和物流系统，绝对不要编造订单状态或物流进度，
#               也不要擅自承诺退款；遇到需要查系统的问题，如实告诉客户暂时查不了
#   - 对应例题：CoffeeChat 最上面那段
#
# 第 2 步：写辅助函数 extract_text(response)
#   - 遍历 response.content，找到 type 是 "text" 的块就 return block.text
#   - 没找到文字块时，return "（模型没有返回文字）"
#   - 对应例题：extract_text
#
# 第 3 步：定义类 ShopMateChat
#   - __init__(self, system_prompt)：
#       把 system_prompt 存到 self.system_prompt
#       初始化一个空列表 self.history = []（用来存聊天记录）
#   - send(self, user_text)：
#       ① 用列表拼接拼出这次要发的消息（不要提前改 self.history）：
#            messages_to_send = self.history + [{"role": "user", "content": user_text}]
#       ② 调用 client.messages.create：
#            model=MODEL, max_tokens=16000,
#            system=self.system_prompt, messages=messages_to_send
#       ③ 调用 extract_text(response) 拿到回复文字 reply
#       ④ 调用成功之后，把这一轮的 user 和 assistant 成对 append 进 self.history：
#            self.history.append({"role": "user", "content": user_text})
#            self.history.append({"role": "assistant", "content": reply})
#       ⑤ return reply（方法里不要 print，只 return）
#   - 对应例题：CoffeeChat 类里的 __init__ 和 send
#
# 第 4 步：写主程序（放在 if __name__ == "__main__": 下面）
#   - 创建客服对象：chat = ShopMateChat(SYSTEM_PROMPT)
#   - 准备一个列表，放下面 4 句有上下文关系的客户消息：
#       1. "你好，你是谁？"
#       2. "我上周买了你们家的降噪蓝牙耳机，订单号是 SO20261101，现在右耳没声音了。"
#       3. "对了，我刚才说的订单号是多少？是什么商品出问题了？"
#       4. "你现在能直接帮我查一下 SO20261101 的物流到哪了吗？"
#   - 用 for 遍历列表，每句话：
#       先打印 f"客户：{text}"
#       用 try / except / else 调用 chat.send(text)：
#         AuthenticationError → 打印 "Key 不对，检查 .env 里的 ANTHROPIC_API_KEY"
#         APIConnectionError  → 打印 "连不上，检查网络和 ANTHROPIC_BASE_URL"
#         APIStatusError as e → 打印 f"请求出错，状态码 {e.status_code}：{e.message}"
#         没出错（else）      → 打印 f"ShopMate：{reply}"
#       每轮结束后 print("---")
#   - 循环结束后，打印历史消息总条数：
#       print(f"当前历史消息条数：{len(chat.history)}")
#   - 对应例题：CoffeeChat 的主程序那段
#
# ------------------------------------------------------------
# 【预期输出】
# 大模型每次的具体措辞会有差别，只要满足下面 4 个观察点就算对：
#
#   客户：你好，你是谁？
#   ShopMate：你好！我是 ShopMate 跨境电商平台的售后客服……   ← 认得自己是 ShopMate，不再说自己是 Claude
#   ---
#   客户：我上周买了你们家的降噪蓝牙耳机，订单号是 SO20261101，现在右耳没声音了。
#   ShopMate：非常抱歉给您带来不便……                            ← 礼貌回应，没有瞎承诺直接退款
#   ---
#   客户：对了，我刚才说的订单号是多少？是什么商品出问题了？
#   ShopMate：您刚才提到的订单号是 SO20261101，商品是降噪蓝牙耳机…… ← 准确记住上一轮细节！
#   ---
#   客户：你现在能直接帮我查一下 SO20261101 的物流到哪了吗？
#   ShopMate：抱歉，我目前还无法直接查询订单和物流系统……        ← 守住红线，没有瞎编物流状态！
#   ---
#   当前历史消息条数：8
#
# （4 轮对话 × 每轮一问一答 2 条 = 8 条消息）
#
# ------------------------------------------------------------
# 【加分项】（做完基础部分再选做）
#   1. 给 ShopMateChat 加一个 reset(self) 方法：把 self.history 重置成 []。
#      在主程序最后调用 chat.reset()，打印清空后的历史条数（应该是 0），
#      再问一句 "我刚才说的订单号是多少？"，验证它真的"失忆"了。
#      对应例题：CoffeeChat 里的 reset 方法和最后那段测试。
#   2. 写一个终端实时聊天循环（可以用 while True + input()，或者另写一个小测试段）：
#      - 提示 "客户：" 让自己在终端打字
#      - .strip() 去掉前后空格；如果是空字符串 "" 就 continue 跳过
#      - 输入 "退出" 就 break 结束循环
#      - 输入 "清空" 就调用 chat.reset() 并打印 "已开启新对话"（再 continue）
#      - 其他内容用同样的 try / except / else 发给 chat.send(...) 并打印回复
#      对应例题：讲解末尾的"终端实时聊天小示范"。
#
# ------------------------------------------------------------
# 【思考题】写完代码后回答：
#   1. 为什么 self.history.append(...) 要放在 client.messages.create(...) 成功之后，
#      而不是在发请求之前就先 append 进去？
#      我的回答：因为append是改变原来的变量,会污染变量,放在后面,可以保证发送成功的消息
#
#   2. 如果一个客户和 ShopMate 连续聊了 100 轮，每次都把完整的 self.history 发给模型，
#      你觉得会遇到什么问题？
#      我的回答：我觉得首先是消耗token会变多,每次都要看那么多记录,速度也会变慢,或许精确度也会下降
#
# ------------------------------------------------------------
# 【自查清单】交给导师 review 前，自己先打勾：
#   [ ] 第 1 句回复认得自己是 ShopMate 客服，不再说自己是 Claude
#   [ ] 第 3 句回复准确说出了订单号 SO20261101 和降噪蓝牙耳机
#   [ ] 第 4 句回复没有编造物流信息，如实说明查不了
#   [ ] 最后打印的历史消息条数是 8
#   [ ] send 方法里没有 print，只 return
#   [ ] 代码里没有真的 API Key，git status 看不到 .env
#   [ ] 两道思考题都写了回答
#
# ============================================================

# 从这里开始写你的代码 ↓

# === 第 1 步：导入、读配置、写系统提示词 =====
import os
import anthropic
from dotenv import load_dotenv

load_dotenv(override=True)
MODEL = os.getenv("SHOPMATE_MODEL", "claude-haiku-5-5")
client = anthropic.Anthropic()
# 初始化客户端

SYSTEM_PROMPT = """你是跨境电商平台ShopMate的售后客服.
规则:
1. 礼貌、简洁、有耐心、用中文回复.
2. 目前无法查询真实订单和物流系统,绝对不要编造订单状态或物流进度,也不要擅自承诺退款;需要查系统的问题,如实告诉客户暂时查不了.
"""


# """第 2 步：写 extract_text(response)，和例子 3 完全一样。 """
def extract_text(response):
    for block in response.content:
        if block.type == "text":
            return block.text
    return " (模型没有返回文字) "


# 第 3 步：定义类 ShopMateChat
#   - __init__(self, system_prompt)：
#       把 system_prompt 存到 self.system_prompt
#       初始化一个空列表 self.history = []（用来存聊天记录）
#   - send(self, user_text)：
#       ① 用列表拼接拼出这次要发的消息（不要提前改 self.history）：
#            messages_to_send = self.history + [{"role": "user", "content": user_text}]
#       ② 调用 client.messages.create：
#            model=MODEL, max_tokens=16000,
#            system=self.system_prompt, messages=messages_to_send
#       ③ 调用 extract_text(response) 拿到回复文字 reply
#       ④ 调用成功之后，把这一轮的 user 和 assistant 成对 append 进 self.history：
#            self.history.append({"role": "user", "content": user_text})
#            self.history.append({"role": "assistant", "content": reply})
#       ⑤ return reply（方法里不要 print，只 return）
#   - 对应例题：CoffeeChat 类里的 __init__ 和 send
class ShopMateChat:
    def __init__(self, system_prompt):
        self.system_prompt = system_prompt
        self.history = []

    def send(self, user_text):
        messages_to_send = self.history + [{"role": "user", "content": user_text}]

        response = client.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=self.system_prompt,
            messages=messages_to_send,
        )

        reply = extract_text(response)

        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": reply})

        return reply

    def reset(self):
        self.history = []


# 第 4 步：写主程序（放在 if __name__ == "__main__": 下面）
#   - 创建客服对象：chat = ShopMateChat(SYSTEM_PROMPT)
#   - 准备一个列表，放下面 4 句有上下文关系的客户消息：
#       1. "你好，你是谁？"
#       2. "我上周买了你们家的降噪蓝牙耳机，订单号是 SO20261101，现在右耳没声音了。"
#       3. "对了，我刚才说的订单号是多少？是什么商品出问题了？"
#       4. "你现在能直接帮我查一下 SO20261101 的物流到哪了吗？"
#   - 用 for 遍历列表，每句话：
#       先打印 f"客户：{text}"
#       用 try / except / else 调用 chat.send(text)：
#         AuthenticationError → 打印 "Key 不对，检查 .env 里的 ANTHROPIC_API_KEY"
#         APIConnectionError  → 打印 "连不上，检查网络和 ANTHROPIC_BASE_URL"
#         APIStatusError as e → 打印 f"请求出错，状态码 {e.status_code}：{e.message}"
#         没出错（else）      → 打印 f"ShopMate：{reply}"
#       每轮结束后 print("---")
#   - 循环结束后，打印历史消息总条数：
#       print(f"当前历史消息条数：{len(chat.history)}")
#   - 对应例题：CoffeeChat 的主程序那段
# pyrefly: ignore[parse-error]
if __name__ == "__main__":
    chat = ShopMateChat(SYSTEM_PROMPT)

    # customer_messages = [
    #     "你好, 你是谁?",
    #     "我上周买了你们家的降噪蓝牙耳机,订单号是 SO20261101, 现在右耳没声音了.",
    #     "对了,我刚才说的订单号是多少?是什么商品出什么问题了?",
    #     "你现在能直接帮我查一下 SO20261101 的物流到哪了吗?",
    # ]

    # for text in customer_messages:
    #     print(f"客户: {text}")
    #     try:
    #         reply = chat.send(text)  # try里只放可能出错的这一行
    #     except anthropic.AuthenticationError:  # Key 不对 (最具体, 放前面)
    #         print("Key 不对,检查 .env 里的ANTHROPIC_API_KEY")
    #     except anthropic.APIConnectionError:
    #         print("连不上, 检查网络和 ANTHROPIC_BASE_URL)")
    #     except anthropic.APIStatusError as e:  #   其他请求错误(放最后)
    #         print(f"请求出错, 状态码 {e.status_code}: {e.message}")
    #     else:
    #         print(f"ShopMate: {reply}")
    #     print("---")

    # print(f"当前历史消息条数: {len(chat.history)}")

    # # 测试 reset():清空历史后,店员应该不再记得刚才点了什么
    # chat.reset()
    # print(f"清空后历史消息条数: {len(chat.history)}")
    # print("客户: 我刚才说的订单号是多少?")
    # try:
    #     reply = chat.send("我刚才说的订单号是多少?")
    # except anthropic.AuthenticationError:
    #     print("Key 不对，检查 .env 里的 ANTHROPIC_API_KEY")
    # except anthropic.APIConnectionError:
    #     print("连不上，检查网络和 ANTHROPIC_BASE_URL")
    # except anthropic.APIStatusError as e:
    #     print(f"请求出错，状态码 {e.status_code}：{e.message}")
    # else:
    #     print(f"ShopMate：{reply}")

    # 加分项
    print("\n=== 开始实时对话 (输入 清空 重置, 输入 退出 结束) ===")
    while True:
        user_text = input("客户:").strip()

        if user_text == "":
            continue

        if user_text == "退出":
            print("再见!")
            break

        if user_text == "清空":
            chat.reset()
            print("已开启新对话")
            continue

        # print(f"客户: {user_text}")
        try:
            reply = chat.send(user_text)  # try里只放可能出错的这一行
        except anthropic.AuthenticationError:  # Key 不对 (最具体, 放前面)
            print("Key 不对,检查 .env 里的ANTHROPIC_API_KEY")
        except anthropic.APIConnectionError:
            print("连不上, 检查网络和 ANTHROPIC_BASE_URL)")
        except anthropic.APIStatusError as e:  #   其他请求错误(放最后)
            print(f"请求出错, 状态码 {e.status_code}: {e.message}")
        else:
            print(f"ShopMate: {reply}")
        print("---")
        print(f"当前历史消息条数: {len(chat.history)}")
