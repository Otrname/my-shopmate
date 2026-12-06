# ============================================================
# 调试练习：用 PyCharm 调试器看程序一步一步怎么走
# 这个文件是练习材料，不是作业，不用自己敲，直接调试运行。
# 每次只练一个案例：把主程序里其他案例那几行前面加 # 注释掉。
# ============================================================


# ---------- 案例 1：看变量怎么一步步变化（循环 + 累加）----------
def case1():
    prices = [89.0, 35.5, 129.0]
    total = 0
    for price in prices:
        total += price
    print(f"案例1 总价：{total}")


# ---------- 案例 2：看函数一层层调用（Frames 变多又变少）----------
def apply_discount(price, rate):
    result = price * rate
    return result


def calc_order(price, qty):
    subtotal = price * qty
    final = apply_discount(subtotal, 0.9)
    return final


def case2():
    money = calc_order(35.5, 2)
    print(f"案例2 打九折后：{money}")


# ---------- 案例 3：程序没报错，但结果不对，用调试器找出 bug ----------
# 需求：统计 C1001 的订单金额总和，正确答案应该是 160.0
def case3():
    orders = {
        "SO1": {"customer_id": "C1001", "total": 89.0},
        "SO2": {"customer_id": "C1002", "total": 129.0},
        "SO3": {"customer_id": "C1001", "total": 71.0},
    }
    total = 0
    for order_id, order in orders.items():
        if order["customer_id"] == "C1001":
            total += order["total"]
    print(f"案例3 C1001 总额：{total}")


# ---------- 案例 4：看装饰器登记 + raise 往上抛 ----------
TOOLS = {}


def tool(func):
    TOOLS[func.__name__] = func
    return func


def find_order(order_id):
    if order_id != "SO1":
        raise KeyError("订单不存在")
    return {"status": "已签收"}


@tool
def get_status(order_id):
    order = find_order(order_id)
    return f"状态：{order['status']}"


def case4():
    for name in ["SO1", "SO9"]:
        try:
            result = TOOLS["get_status"](name)
        except KeyError:
            print(f"案例4 {name}：没找到")
        else:
            print(f"案例4 {name}：{result}")


if __name__ == "__main__":
    # case1()
    # case2()
    # case3()
    case4()
