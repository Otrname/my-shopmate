# # 阶段 1 第 4 课：装饰器入门
# # 1. 函数也是一个"东西"
# # region
# # def greet(name):
# #     return f"你好, {name}"
# #
# #
# # f = greet
# # print(f("小明"))
# # print(f.__name__)
# #
# # actions = {"hi": greet}
# # print(actions["hi"]("Alice"))
#
# # endregion
#
# # 2. 函数里可以定义函数，还可以把它 return 出去
# # region
# # def make_greeter(shop):
# #     def greeter(name):
# #         return f"欢迎光临 {shop}, {name}!"
# #
# #     return greeter
# #
# #
# # g = make_greeter("ShopMate")
# # print(g("小明"))
#
#
# # endregion
#
# # 3. 装饰器 = 给函数套个"外壳"
# # region
# # def log_call(func):
# #     def wrapper(name):
# #         print(f"[日志] 开始调用 {func.__name__}")
# #         result = func(name)
# #         print(f"[日志] 调用结束")
# #         return result
# #
# #     return wrapper
# #
# #
# # @log_call
# # def greet(name):
# #     return f"你好, {name}"
# #
# #
# # print(greet("小明"))
# # endregion
#
# # 4. 注册型装饰器：不套壳，只登记（作业的核心）
# # region
# # ACTIONS = {}
# #
# #
# # def register(func):
# #     ACTIONS[func.__name__] = func
# #     return func
# #
# #
# # @register
# # def say_hi(name):
# #     return f"嗨, {name}"
# #
# #
# # @register
# # def say_bye(name):
# #     return f"再见, {name}"
# #
# #
# # for action_name in ACTIONS:
# #     print(action_name)
# #
# # print(ACTIONS["say_bye"]("小明"))
# #endregion
#
# #5. 孪生例题：商品工具箱 🧰（和作业结构一模一样）
# #region
#
# # 第 1 步：准备数据
# products = {
#     "P001": {"seller_id": "S1", "name": "耳机", "stock": 10},
#     "P002": {"seller_id": "S1", "name": "充电宝", "stock": 5},
#     "P003": {"seller_id": "S2", "name": "手表", "stock": 3},
# }
#
# # 第 2 步：准备登记簿和装饰器
# TOOLS = {}
#
#
# def tool(func):
#     TOOLS[func.__name__] = func
#     return func
#
# # 第 3 步：写查找函数 find_product(product_id, seller_id)
# def find_product(product_id, seller_id):
#     if product_id not in products:
#         raise KeyError("商品不存在")
#     product = products[product_id]
#     if product["seller_id"] != seller_id:
#         raise PermissionError("无权查看其他商家的商品")
#     return product
#
# # 第 4 步：写两个工具，头上都加 @tool
# @tool
# def get_name(product_id, seller_id):
#     product = find_product(product_id, seller_id)
#     return f"商品 {product_id} 的名称是：{product['name']}"
#
#
# @tool
# def get_stock(product_id, seller_id):
#     product = find_product(product_id, seller_id)
#     return f"商品 {product_id} 的库存是：{product['stock']}"
#
# @tool
# def get_info(product_id, seller_id):
#     product = find_product(product_id, seller_id)
#     return f"{product['name']}, {product['stock']}"
#
#
# # 第 5 步：写调度函数 call_tool(name, product_id, seller_id)
# def log_call(func):
#     def wrapper(name, product_id, seller_id):
#         print(f"[日志] 调用工具 {name}，商品 {product_id}")
#         result = func(name, product_id, seller_id)
#         return result
#     return wrapper
#
# # 第 6 步：写日志装饰器 log_call，加在 call_tool 头上
# @log_call
# def call_tool(name, product_id, seller_id):
#     if name not in TOOLS:
#         return f"没有这个工具：{name}"
#     try:
#         result = TOOLS[name](product_id, seller_id)
#     except (KeyError, PermissionError):
#         return "抱歉，没有找到这个商品。"
#     else:
#         return result
#
# # 第 7 步：写主程序（放在 if __name__ == "__main__": 下面）
# if __name__ == "__main__":
#     print("已注册的工具：")
#     for tool_name in TOOLS:
#         print(tool_name)
#     print("---")
#     print(call_tool("get_name", "P002", "S1"))
#     print(call_tool("get_stock", "P001", "S1"))
#     print(call_tool("get_stock", "P003", "S1"))
#     print(call_tool("get_info", "P001", "S1"))
#     print(call_tool("delete", "P001", "S1"))

def check(n):
    print("开始检查")
    if n < 0:
        raise ValueError("不能是负数")
    print("检查通过")
    return n

try:
    check(-1)
    print("这行会执行吗？")
except ValueError:
    print("接住了")

print("程序继续")