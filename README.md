# my-shopmate

跨境电商售后客服 Agent（ShopMate），在 AI 导师指导下从 0 到 1 亲手重写。

## 目录结构

```
my-shopmate/
├── main.py                 项目入口
├── data/                   模拟数据（订单等）
├── notes/                  学习笔记，规则见 notes/README.md
├── practice/               每课的练习，按阶段分文件夹
│   ├── stage1_python/      阶段 1：Python 补课
│   └── stage2_llm/         阶段 2：第一次调用大模型
├── .env.example            配置模板（可以提交）
├── .env                    真实配置和 API Key（不提交，自己复制模板填写）
├── CLAUDE.md               给 AI 导师的交接说明和学习进度
└── pyproject.toml / uv.lock  依赖
```

## 练习文件命名

| 文件名 | 是什么 |
|---|---|
| `lessonN_follow.py` | 第 N 课的跟练 |
| `lessonN_homework_xxx.py` | 第 N 课的作业，题目写在文件开头 |

## 运行

所有命令都在项目根目录执行（代码里读 `data/` 用的是相对路径）：

```bash
uv run main.py
uv run practice/stage2_llm/lesson1_homework_first_call.py
```

## 配置

```bash
cp .env.example .env
```

然后在 `.env` 里填好中转站的 Key、地址和模型名。`.env` 已在 `.gitignore` 里，永远不会被提交。
