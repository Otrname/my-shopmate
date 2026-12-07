# ============================================================
# 阶段 2 第 1 课作业：ShopMate 第一次开口说话
# 运行方式：uv run practice/stage2_llm/lesson1_homework_first_call.py
# 对照例题：跟练里的"一句话诗人"（例子 3），结构一模一样
# ============================================================
#
# 【场景】
# 到目前为止，ShopMate 的回答都是你在代码里写死的。
# 这节课让它第一次真正调用 Claude：客户问一句，Claude 现场回答一句。
#
# ------------------------------------------------------------
# 【准备】（做作业之前必须先完成）
#   1. 已经运行过 uv add anthropic python-dotenv
#   2. 项目根目录有 .env 文件，里面填好了 ANTHROPIC_API_KEY、ANTHROPIC_BASE_URL、SHOPMATE_MODEL
#   3. 跟练例子 1（检查 .env 读取）运行结果三行都正常
#
# ------------------------------------------------------------
# 【分步任务】（每一步都能在例题"一句话诗人"里找到对应写法）
#
# 第 1 步：导入和读取配置
#   - import os、import anthropic、from dotenv import load_dotenv
#   - load_dotenv(override=True)
#   - MODEL = os.getenv("SHOPMATE_MODEL", "claude-haiku-5-5")
#   - client = anthropic.Anthropic()
#   - 对应例题：最上面那几行
#
# 第 2 步：写函数 ask_shopmate(question)
#   - 调用 client.messages.create，model 用 MODEL，max_tokens 用 16000
#   - messages 里只有一条 user 消息，内容就是 question（不用像例题那样再拼一句话）
#   - 遍历 response.content，找到 type 是 "text" 的那块，return 它的 .text
#   - 一块文字都没有时，return "（模型没有返回文字）"
#   - 函数里不要 print，只 return
#   - 对应例题：ask_poet
#
# 第 3 步：写主程序（放在 if __name__ == "__main__": 下面）
#   - 准备一个列表，放下面 2 个客户问题：
#       "你好，你是谁？"
#       "我买的耳机还没到，一般国际物流要多久？"
#   - 用 for 遍历列表，每个问题：
#       先打印 "客户：" + 问题
#       用 try / except / else 调用 ask_shopmate：
#         AuthenticationError → 打印 "Key 不对，检查 .env 里的 ANTHROPIC_API_KEY"
#         APIConnectionError  → 打印 "连不上，检查网络和 ANTHROPIC_BASE_URL"
#         APIStatusError      → 打印 "请求出错，状态码 xxx：错误信息"（用 as e 拿到 e.status_code 和 e.message）
#         没出错              → 打印 "ShopMate：" + 回答
#       每个问题结束后 print("---")
#   - 对应例题：主程序那段
#
# ------------------------------------------------------------
# 【预期输出】
# 大模型每次的回答都不一样，所以"ShopMate："后面的内容和下面不同是正常的，
# 只要格式一样、回答通顺就算对：
#
#   客户：你好，你是谁？
#   ShopMate：你好！我是 Claude，……（一段自我介绍）
#   ---
#   客户：我买的耳机还没到，一般国际物流要多久？
#   ShopMate：国际物流一般需要……（一段解释）
#   ---
#
# 注意第一个回答：它会说自己是 Claude，而不是 ShopMate 客服。
# 这很正常，因为我们还没告诉它"你是谁"。下一课的"系统提示词"就是解决这个的。
#
# 【故意出错检查】（做完基础部分一定要试，学会看错误）
#   把 .env 里的 Key 随便改错一个字母再运行，应该看到：
#     客户：你好，你是谁？
#     Key 不对，检查 .env 里的 ANTHROPIC_API_KEY
#   （有的中转站对错 Key 返回的不是 AuthenticationError，而是别的状态码，
#    那就会走到 APIStatusError 分支，打印出状态码。两种都算正常，记下你看到的是哪个。）
#   试完记得把 Key 改回来！
#
# ------------------------------------------------------------
# 【思考题】写完代码后回答：
#   为什么 Key 要放在 .env 里，而不是直接写在代码里 client = anthropic.Anthropic(api_key="sk-xxx")？
#   我的回答：因为这样key就直接看得到了,到时候提交到github也会写在里面,别人用我的key就可以花费我的额度
#
# ------------------------------------------------------------
# 【自查清单】交给导师 review 前，自己先打勾：
#   [ ] 两个问题都拿到了 Claude 的回答
#   [ ] 故意改错 Key 时，程序没有崩溃，打印了友好提示
#   [ ] 代码里、聊天里都没有出现真的 Key
#   [ ] git status 里看不到 .env（说明它被 .gitignore 挡住了）
#   [ ] 思考题写了回答
#
# ============================================================

# 从这里开始写你的代码 ↓

# 第 1 步：导入和读取配置
import os
import anthropic
from dotenv import load_dotenv

load_dotenv(override=True)
MODEL = os.getenv("SHOPMATE_MODEL", "claude-haiku-5-5")
client = anthropic.Anthropic()

# 第 2 步：写函数 ask_shopmate(question)
#   - 调用 client.messages.create，model 用 MODEL，max_tokens 用 16000
#   - messages 里只有一条 user 消息，内容就是 question（不用像例题那样再拼一句话）
#   - 遍历 response.content，找到 type 是 "text" 的那块，return 它的 .text
#   - 一块文字都没有时，return "（模型没有返回文字）"
#   - 函数里不要 print，只 return
#   - 对应例题：ask_poet

def ask_shopmate(question):
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": question}],
    )
    for block in response.content:
        if block.type == "text":
            return block.text
    return "(模型没有返回文字)"


# 第 3 步：写主程序（放在 if __name__ == "__main__": 下面）
#   - 准备一个列表，放下面 2 个客户问题：
#       "你好，你是谁？"
#       "我买的耳机还没到，一般国际物流要多久？"
#   - 用 for 遍历列表，每个问题：
#       先打印 "客户：" + 问题
#       用 try / except / else 调用 ask_shopmate：
#         AuthenticationError → 打印 "Key 不对，检查 .env 里的 ANTHROPIC_API_KEY"
#         APIConnectionError  → 打印 "连不上，检查网络和 ANTHROPIC_BASE_URL"
#         APIStatusError      → 打印 "请求出错，状态码 xxx：错误信息"（用 as e 拿到 e.status_code 和 e.message）
#         没出错              → 打印 "ShopMate：" + 回答
#       每个问题结束后 print("---")
#   - 对应例题：主程序那段
if __name__ == "__main__":
    for question in ["你好，你是谁？", "我买的耳机还没到，一般国际物流要多久？"]:
        print(f"客户：{question}")                # ① try 之前：每个问题都先打印
        try:
            answer = ask_shopmate(question)       # ② try 里只放这一行
        except anthropic.AuthenticationError:
            print("Key 不对，检查 .env 里的 ANTHROPIC_API_KEY")
        except anthropic.APIConnectionError:
            print("连不上，检查网络和 ANTHROPIC_BASE_URL")
        except anthropic.APIStatusError as e:
            print(f"请求出错，状态码 {e.status_code}：{e.message}")
        else:
            print(f"ShopMate：{answer}")          # ③ 成功才打印回答
        print("---")                            # ④ 和 try 对齐：不管成功失败，每个问题后都打印
