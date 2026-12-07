# ============================================================
# 阶段 1 第 4 课作业：工具注册表（用装饰器登记客服工具）
# 运行方式：uv run practice/stage1_python/lesson4_homework_tool_registry.py
# 对照例题：跟练里的"商品工具箱"（例子 5），结构一模一样
# ============================================================
#
# 【场景】
# 以后 ShopMate 接入大模型后，流程是这样的：
#   客户问"我的订单到哪了？" → 大模型决定："调用 get_status 工具"
#   → 程序按名字 "get_status" 找到对应的函数 → 执行 → 把结果交回给大模型
# 所以程序里要有一本"工具登记簿"：名字 → 函数。
# 这节课用装饰器 @tool 来登记工具：写一个函数，头上加个 @tool，它就自动进了登记簿。
# 参考项目里的 @server.tool() 就是这个思路。
#
# ------------------------------------------------------------
# 【数据从哪来】
# 还是 data/orders.json，4 个订单：
#
#   订单号        客户    状态     商品                              金额
#   SO20261101   C1001   已签收   降噪蓝牙耳机 Pro 2                  89.0 USD
#   SO20261115   C1001   运输中   20000mAh 快充移动电源 ×2            71.0 USD
#   SO20261120   C1002   已付款   智能手表 S3                        129.0 EUR
#   SO20261003   C1003   已签收   65W 氮化镓充电器、Type-C 数据线    5960.0 JPY
#
# 这次用第 1 课的写法，在文件最上面读进字典 orders 就行（不用类）。
#
# ------------------------------------------------------------
# 【分步任务】（每一步都能在例题"商品工具箱"里找到对应的写法）
#
# 第 1 步：读取数据
#   with open + json.load，读成字典 orders。
#
# 第 2 步：准备登记簿和装饰器
#   - 定义一个空字典 TOOLS = {}
#   - 写装饰器 tool(func)：把 func 用它的名字（func.__name__）登记进 TOOLS，然后 return func
#   - 对应例题：tool
#
# 第 3 步：写查找函数 find_order(order_id, customer_id)
#   - 规则和第 2 课 get_order 一模一样：不存在 → raise KeyError；不是这个客户的 → raise PermissionError；
#     否则 return 订单字典
#   - 它不是工具，头上不加 @tool
#   - 对应例题：find_product
#
# 第 4 步：写两个工具，头上都加 @tool
#   - get_status(order_id, customer_id)：调用 find_order 拿到订单，
#     return 一句话："订单 SO20261115 的状态是：运输中"
#   - get_total(order_id, customer_id)：调用 find_order 拿到订单，
#     return 一句话："订单 SO20261101 的金额是：89.0 USD"
#   - 对应例题：get_name、get_stock
#
# 第 5 步：写调度函数 call_tool(name, order_id, customer_id)
#   - 名字不在 TOOLS 里 → return "没有这个工具：xxx"（xxx 是传进来的名字）
#   - 用 try / except / else 调用 TOOLS[name](order_id, customer_id)：
#       出错（KeyError、PermissionError）→ return "抱歉，没有找到这个订单，请检查订单号是否正确。"
#       没出错 → return 工具的结果
#   - 对应例题：call_tool（先不加 @log_call，那是加分项）
#
# 第 6 步：写主程序（放在 if __name__ == "__main__": 下面）
#   - 先打印"已注册的工具："，再用 for 遍历 TOOLS，把每个工具名打印出来
#   - 然后 print("---")，再按顺序调用 4 次 call_tool 并打印结果（见下面预期输出）
#
# ------------------------------------------------------------
# 【预期输出】（基础部分）
#
#   已注册的工具：
#   get_status
#   get_total
#   ---
#   订单 SO20261115 的状态是：运输中
#   订单 SO20261101 的金额是：89.0 USD
#   抱歉，没有找到这个订单，请检查订单号是否正确。
#   没有这个工具：refund
#
# 这 4 行分别是：
#   call_tool("get_status", "SO20261115", "C1001")   查自己的订单状态
#   call_tool("get_total",  "SO20261101", "C1001")   查自己的订单金额
#   call_tool("get_status", "SO20261120", "C1001")   查别人的订单（被拒绝）
#   call_tool("refund",     "SO20261101", "C1001")   调用一个不存在的工具
#
# ------------------------------------------------------------
# 【加分项】（做完基础部分再做）
#   写一个日志装饰器 log_call，加在 call_tool 头上，每次调用前先打印一行日志。
#   对应例题：log_call。加上后完整输出变成：
#
#   已注册的工具：
#   get_status
#   get_total
#   ---
#   [日志] 调用工具 get_status，订单 SO20261115
#   订单 SO20261115 的状态是：运输中
#   [日志] 调用工具 get_total，订单 SO20261101
#   订单 SO20261101 的金额是：89.0 USD
#   [日志] 调用工具 get_status，订单 SO20261120
#   抱歉，没有找到这个订单，请检查订单号是否正确。
#   [日志] 调用工具 refund，订单 SO20261101
#   没有这个工具：refund
#
# ------------------------------------------------------------
# 【思考题】写完代码后回答：
#   如果现在要新增第 3 个工具（比如查商品件数），你的代码要改哪些地方？
#   和"在 call_tool 里写一长串 if name == "get_status": ... elif name == "get_total": ..."比，
#   用 @tool 登记簿有什么好处？
#   我的回答：
#
# ------------------------------------------------------------
# 【自查清单】交给导师 review 前，自己先打勾：
#   [ ] 运行结果和预期输出完全一致
#   [ ] tool 装饰器最后有 return func
#   [ ] find_order 头上没有 @tool，所以它不会出现在"已注册的工具"里
#   [ ] 工具函数里没有 print，只 return
#   [ ] 思考题写了回答
#
# ============================================================

# 从这里开始写你的代码 ↓

# 第1步,准备数据
import json

with open("data/orders.json", encoding="utf-8") as f:
    orders = json.load(f)

# 第2步,准备登记簿和装饰器
TOOLS = {}

# 注册装饰器
def tool(func):
    TOOLS[func.__name__] = func
    return func

# 第 3 步:写查找函数 find_product(product_id, seller_id)
def find_order(order_id, customer_id):
    if order_id not in orders:
        raise KeyError("订单不存在")
    order = orders[order_id]
    if order["customer_id"] != customer_id:
        raise PermissionError("无权查询他人订单")
    return order

#第四步
@tool
def get_status(order_id, customer_id):
    order = find_order(order_id, customer_id)
    return f"订单 {order_id} 的状态是：{order['status']}"


@tool
def get_total(order_id, customer_id):
    order = find_order(order_id, customer_id)
    return f"订单 {order_id} 的金额是：{order['total']} {order['currency']}"

#第五步
def call_tool(name, order_id, customer_id):
    if name not in TOOLS:
        return f"没有这个工具：{name}"
    try:
        result = TOOLS[name](order_id, customer_id)
    except (KeyError, PermissionError):
        return "抱歉，没有找到这个订单，请检查订单号是否正确。"
    else:
        return result

#第六步
if __name__ == "__main__":
    print("已注册的工具：")
    for tool_name in TOOLS:
        print(tool_name)
    print("---")
    print(call_tool("get_status", "SO20261115", "C1001"))
    print(call_tool("get_total", "SO20261101", "C1001"))
    print(call_tool("get_status", "SO20261120", "C1001"))
    print(call_tool("refund", "SO20261101", "C1001"))






