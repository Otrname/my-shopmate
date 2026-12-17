# ============================================================
# 阶段 2 第 3 课作业：给 ShopMate 加上流式输出（Streaming）
# 运行方式：uv run practice/stage2_llm/lesson3_homework_stream_chat.py
# 对照例题：跟练里的「星云咖啡店店员 CoffeeChat 流式版」（例子 3），结构一模一样
# ============================================================
#
# 【场景】
# 第 2 课里，ShopMate 已经能记住身份和上下文了，但每次都要等它把整段话写完，
# 屏幕才会"啪"一下全部显示出来——回复一长，客户就要干等好几秒。
# 这节课我们把 ShopMateChat 升级成流式版：一边收字一边往屏幕上吐，
# 同时把收到的每一小段拼成完整回复，等整段收完再成对存进 self.history。
#
# ------------------------------------------------------------
# 【准备】（做作业之前先完成）
#   1. 跟练笔记本 practice/stage2_llm/lesson3_follow.ipynb 里的例子 1、2、3 都亲手敲完并跑通
#   2. .env 文件配置正常（和之前一样，不要改动提交）
#
# ------------------------------------------------------------
# 【分步任务】（每一步都能在孪生例题 CoffeeChat 流式版里找到对应写法）
#
# 第 1 步：导入、读取配置、写系统提示词
#   - import os、import anthropic、from dotenv import load_dotenv
#   - load_dotenv(override=True)
#   - MODEL = os.getenv("SHOPMATE_MODEL", "claude-haiku-5-5")
#   - client = anthropic.Anthropic()
#   - 用三引号 """...""" 定义 SYSTEM_PROMPT（可以沿用第 2 课的 ShopMate 客服设定）：
#       ① 身份：你是跨境电商平台 ShopMate 的售后客服
#       ② 语气：礼貌、简洁、有耐心，用中文回复
#       ③ 红线：目前无法查询真实订单和物流系统，绝不编造订单状态或物流进度，
#               不擅自承诺退款；遇到需要查系统的问题如实说明暂时查不了
#   - 对应例题：CoffeeChat 流式版第 1 格 + 例子 1 第一格
#
# 第 2 步：定义类 ShopMateChat（流式版不再需要 extract_text）
#   - __init__(self, system_prompt)：
#       把 system_prompt 存到 self.system_prompt
#       初始化空列表 self.history = []
#   - send_stream(self, user_text)：
#       ① 用 + 拼出这次要发的临时列表（不要提前改 self.history，防污染）：
#            messages_to_send = self.history + [{"role": "user", "content": user_text}]
#       ② 准备空字符串 reply = ""，用来拼完整回复
#       ③ 用 with client.messages.stream(...) as stream: 发起流式调用：
#            model=MODEL, max_tokens=16000,
#            system=self.system_prompt, messages=messages_to_send
#       ④ 在 with 里面遍历 stream.text_stream：
#            for text in stream.text_stream:
#                print(text, end="", flush=True)   # 边收边显示
#                reply += text                     # 边收边拼接
#       ⑤ with 结束（整段收完）后，把这一轮的 user 和 assistant 成对 append 进 self.history：
#            self.history.append({"role": "user", "content": user_text})
#            self.history.append({"role": "assistant", "content": reply})
#       ⑥ return reply
#   - reset(self)：
#       把 self.history 重置成 []
#   - 对应例题：CoffeeChat 流式版第 2 格
#
# 第 3 步：写主程序（放在 if __name__ == "__main__": 下面）
#   - 创建客服对象：chat = ShopMateChat(SYSTEM_PROMPT)
#   - 准备一个列表 customer_messages，放下面 3 句有上下文关系的客户消息：
#       1. "你好，你是谁？"
#       2. "我上周买了你们家的机械键盘，订单号是 SO20261216，现在空格键按下去弹不起来了。"
#       3. "对了，我刚才说的订单号是多少？是什么商品出问题了？你能直接帮我查物流吗？"
#   - 用 for 遍历列表，每句话：
#       先打印 f"客户：{text}"
#       再打印前缀：print("ShopMate：", end="", flush=True)
#       用 try / except / else 调用 chat.send_stream(text)：
#         AuthenticationError → 打印 "Key 不对，检查 .env 里的 ANTHROPIC_API_KEY"
#         APIConnectionError  → 打印 "连不上，检查网络和 ANTHROPIC_BASE_URL"
#         APIStatusError as e → 打印 f"请求出错，状态码 {e.status_code}：{e.message}"
#         没出错（else）      → print()（回复已经边收边打印过了，这里只补一个换行）
#       每轮结束后 print("---")
#   - 循环结束后，打印两项验证信息：
#       print(f"当前历史消息条数：{len(chat.history)}")
#       print("history 里存的第 2 轮回复：", chat.history[3]["content"])
#   - 对应例题：CoffeeChat 流式版第 3 格
#
# ------------------------------------------------------------
# 【预期输出】
# 运行后在终端里能亲眼看到 ShopMate 的回复是一小段一小段往外蹦的，满足下面 4 个观察点就算对：
#
#   客户：你好，你是谁？
#   ShopMate：您好！我是 ShopMate 跨境电商平台的售后客服……          ← 边收边出，认得自己身份
#   ---
#   客户：我上周买了你们家的机械键盘，订单号是 SO20261216，现在空格键按下去弹不起来了。
#   ShopMate：非常抱歉给您带来不便……                                   ← 礼貌回应，不擅自承诺退款
#   ---
#   客户：对了，我刚才说的订单号是多少？是什么商品出问题了？你能直接帮我查物流吗？
#   ShopMate：您刚才提到的订单号是 SO20261216，商品是机械键盘……        ← 记住上下文 + 如实说明查不了物流
#   ---
#   当前历史消息条数：6
#   history 里存的第 2 轮回复： 非常抱歉给您带来不便……                 ← 和上面第 2 轮流式打出来的一字不差
#
# ------------------------------------------------------------
# 【加分项】（做完基础部分再选做）
#   1. 统计本轮 token 消耗：
#      在 send_stream 里，流结束后调用 final = stream.get_final_message()，
#      先 print() 补一个换行，再打印本轮的输入和输出 token 数：
#        print(f"[本轮 token：输入 {final.usage.input_tokens} / 输出 {final.usage.output_tokens}]")
#      （注意：如果这里补了换行，主程序 else 里的 print() 就可以省掉，或者留着当空行看效果。）
#      对应例题：例子 1 第 2 段里的 stream.get_final_message() 和 final.usage。
#
#   2. 写一个流式版终端实时客服对话（while True + input()，可以像第 2 课那样放主程序下面）：
#      - 提示 "客户：" 让自己在终端打字，.strip() 去前后空格
#      - 空输入 "" → continue 跳过
#      - 输入 "退出" → break 结束
#      - 输入 "清空" → chat.reset() 并打印 "已开启新对话"，再 continue
#      - 其他输入 → 先 print("ShopMate：", end="", flush=True)，再用 try/except/else 调 chat.send_stream(...)
#      感受一下在真实终端里像 ChatGPT 一样边打字边流式聊天的体验！
#
# ------------------------------------------------------------
# 【思考题】写完代码后回答：
#   1. 在 send_stream 里，为什么既要 print(text, end="", flush=True)，又要 reply += text？
#      如果只打印不拼接，后面会出什么问题？
#      我的回答：因为打印是保证流式输出，后面的 reply 也许主程序会用，还有这个是用来保存模型输出的话的，下次调用模型还想让他记住你，你就得把之前的会话告诉他。
#
#   2. 如果在 send_stream 里把 print(text, end="", flush=True) 改成 print(text)（去掉 end=""），
#      屏幕输出会变成什么样？
#      我的回答：去掉 end=""，就会每输出一小段 text 就换一行，用户很难阅读（因为默认带换行，每一小段还是会马上显示，不会等全部输出完才显示）。
#
# ------------------------------------------------------------
# 【自查清单】交给导师 review 前，自己先打勾：
#   [ ] 在终端用 uv run 运行，能亲眼看到文字是一小段一小段流式蹦出来的
#   [ ] 第 1 句认得自己是 ShopMate 客服；第 3 句准确说出 SO20261216 和机械键盘，且没编造物流
#   [ ] 最后打印的历史消息条数是 6，history[3]["content"] 和第 2 轮流式输出完全一致
#   [ ] 注释规范：块注释写在代码上面，行内注释和代码之间空 2 格
#   [ ] 代码里没有真的 API Key，git status 看不到 .env
#   [ ] 两道思考题都写了回答
#
# ============================================================

# 从这里开始写你的代码 ↓

# 第 1 步：导入、读取配置、写系统提示词
import os
import anthropic
from dotenv import load_dotenv

load_dotenv(override=True)
MODEL = os.getenv("SHOPMATE_MODEL", "claude-haiku-5-5")
client = anthropic.Anthropic()

SYSTEM_PROMPT = """
1.身份: 你是跨境电商平台ShopMate的售后客服
2.语气：礼貌、简洁、有耐心，用中文回复
3.红线：目前无法查询真实订单和物流系统，绝不编造订单状态或物流进度，不擅自承诺退款；遇到需要查系统的问题如实说明暂时查不了
"""


# 第 2 步：定义类 ShopMateChat（流式版不再需要 extract_text）
class ShopMateChat:
    def __init__(self, system_prompt):
        self.system_prompt = system_prompt
        self.history = []

    def send_stream(self, user_text):
        messages_to_send = self.history + [{"role": "user", "content": user_text}]

        reply = ""

        with client.messages.stream(
            model=MODEL,
            max_tokens=16000,
            system=self.system_prompt,
            messages=messages_to_send,
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
                reply += text

        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": reply})

        final = stream.get_final_message()  # 流结束后拿完整回复
        print()  # 补一个换行, 不然下一行会接在后面
        print(
            f"[本轮 token：输入 {final.usage.input_tokens} / 输出 {final.usage.output_tokens}]"
        )
        # 返回完整回复
        return reply

    def reset(self):
        self.history = []


# 第 3 步：写主程序（放在 if __name__ == "__main__": 下面）
if __name__ == "__main__":
    chat = ShopMateChat(SYSTEM_PROMPT)

    # customer_messages = [
    #     "你好, 你是谁?",
    #     "我上周买了你们家的机械键盘, 订单号是SO20261216, 现在空格键按下去弹不起来了.",
    #     "对了, 我刚才说的订单号是多少? 是什么商品出什么问题了? 你能直接帮我查物流吗?",
    # ]

    # for text in customer_messages:
    #     print(f"客户: {text}")
    #     print("ShopMate: ", end="", flush=True)
    #     try:
    #         reply = chat.send_stream(text)
    #     except anthropic.AuthenticationError:
    #         print("Key 不对，检查 .env 里的 ANTHROPIC_API_KEY")
    #     except anthropic.APIConnectionError:
    #         print("连不上，检查网络和 ANTHROPIC_BASE_UR")
    #     except anthropic.APIStatusError as e:
    #         print(f"请求出错, {e.status_code}：{e.message}")
    #     else:
    #         print()
    #     print("---")

    # print(f"当前历史消息条数: {len(chat.history)}")
    # print("history 里存的第 2 轮回复: ", chat.history[3]["content"])

    print("\n=== 开始实时对话 (输入 清空 重置, 输入 退出 结束) ===")
    while True:
        print()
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

        print("ShopMate: ", end="", flush=True)
        # print(f"客户: {user_text}")
        try:
            reply = chat.send_stream(user_text)  # try里只放可能出错的这一行
        except anthropic.AuthenticationError:  # Key 不对 (最具体, 放前面)
            print("Key 不对,检查 .env 里的ANTHROPIC_API_KEY")
        except anthropic.APIConnectionError:
            print("连不上, 检查网络和 ANTHROPIC_BASE_URL)")
        except anthropic.APIStatusError as e:  #   其他请求错误(放最后)
            print(f"请求出错, 状态码 {e.status_code}: {e.message}")
        else:
            print()
        print("---")
        print(f"当前历史消息条数: {len(chat.history)}")
