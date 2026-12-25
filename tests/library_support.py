"""Shared test data for the library chapter and lifecycle contracts."""

from __future__ import annotations

import base64
import re
from pathlib import Path

VERIFY_NOTE = "scope=new; verification=re-derived; cold=read; findings=0; not_checked=none; evidence=test"
PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/p9sAAAAASUVORK5CYII="
)
SVG_1X1 = '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"><rect width="1" height="1" fill="#fff"/></svg>\n'


def chapter_body(title: str = "测试章") -> str:
    return f"""# {title}

**为什么学**：为了验证一章能不能完整走通。

**学习目标**：能复述定义、完成一个练习并检查答案。

**读前自测**：会用 Python 打印字符串吗？

## 0. 读前说明

读者：测试读者。先修：基本 Python。范围与不覆盖：只覆盖本章的测试定义；不涉及连接。

## 1. 问题与直观

一个具体问题：如果重复做同一件事，怎样少写重复代码？**检查点 C1** 你会把重复部分叫什么？

## 2. 核心内容

### 2.1 一个函数

函数把一段可复用的步骤起名字。**微例**：`len("abc")` 返回 3。

![一张说明函数调用的示意图](../../figures/__ID__/sample.png)

*图 1：函数定义与调用。*

### 2.2 一个调用

调用函数会执行它的步骤。**检查点 C2** 函数名和调用括号是谁的一部分？

## 3. 示例与解析

完整示例：把 `print("a"); print("b")` 放进 `def show()`，调用 `show()` 输出两行。检查：输出行数从 2 变为 1 次调用。

## 4. 常见误区

| 错误 | 为什么诱人 | 正确做法 |
|---|---|---|
| 定义后不调用 | 看起来已经写了 | 调用才会执行 |

## 5. 本章小结

函数给步骤命名，调用执行步骤，示例验证输出。边界与下一步：本章不讨论参数传递的细节。

## 6. 练习

1. 写出一个打印 `ok` 的函数并调用它。
2. 判断：只定义函数会执行函数体吗？说明理由。

## 7. 参考答案

**C1.** 复用/函数。

**C2.** 函数名在调用括号之前。

**1.** `def f(): print("ok")` 后调用 `f()`；关键在调用。

**2.** 不会；定义只创建名字，调用才执行。

## 8. 术语与符号

| 术语/符号 | 含义 | 首次出现 |
|---|---|---|
| 函数 | 可复用的步骤命名 | §2.1 |
| 调用 | 执行函数 | §2.2 |

## 9. 来源与依据

[Python 教程：定义函数](https://docs.python.org/zh-cn/3/tutorial/controlflow.html#defining-functions) 支持函数与调用的基本说法。
"""


def set_body(workspace: Path, record_id: str, body: str) -> Path:
    body = body.replace("__ID__", record_id)
    path = workspace / "vault" / "library" / "entries" / f"{record_id}.md"
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    end = lines.index("---", 1)
    front = lines[: end + 1]
    h1 = re.search(r"(?m)^# (.+)$", body)
    if h1:
        title = h1.group(1).strip()
        front = [
            f"title: {title}" if line.startswith("title:") else line
            for line in front
        ]
    path.write_text("\n".join(front) + "\n\n" + body, encoding="utf-8")
    package = workspace / "vault" / "figures" / record_id
    package.mkdir(parents=True, exist_ok=True)
    (package / "sample.png").write_bytes(PNG_1X1)
    (package / "sample.svg").write_text(SVG_1X1, encoding="utf-8")
    (package / "figures.py").write_text('"""Test figure generator."""\n', encoding="utf-8")
    return path
