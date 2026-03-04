---
name: trae-chat
description: 与 Trae IDE 的 AI 对话框进行交互。当用户想要与 Trae 对话、发送消息给 Trae AI、获取 Trae AI 的回复、检查 Trae AI 状态、打开项目/文件夹时使用。支持发送消息、等待响应、获取聊天记录、打开文件夹等操作。
---

# Trae Chat - Trae IDE AI 对话控制器

通过 Pywinauto UIA 后端控制 Trae IDE 的 AI 对话框，实现发送消息和获取回复的功能。

## 功能

- 连接到 Trae 窗口
- 激活 AI 对话框
- 发送文本消息
- 发送消息并等待回复
- 检查 AI 响应状态
- 获取聊天消息记录
- 打开文件夹/项目
- 获取当前项目名称

## 使用方法

### 发送消息给 Trae AI 并获取回复

```bash
python scripts/trae_wrapper.py chat --text "你的问题"
```

这会：
1. 连接到 Trae 窗口
2. 激活 AI 对话框
3. 发送文本并按回车
4. 等待 AI 响应完成
5. 返回聊天消息

### 仅发送文本（不等待回复）

```bash
python scripts/trae_wrapper.py send --text "你的文本"
```

### 打开文件夹

```bash
# 打开指定文件夹
python scripts/trae_wrapper.py open-folder --path "C:\path\to\project"

# 打开文件夹选择对话框
python scripts/trae_wrapper.py open-folder
```

### 获取当前项目

```bash
python scripts/trae_wrapper.py project
```

### 获取当前聊天消息

```bash
python scripts/trae_wrapper.py messages
```

### 检查状态

```bash
python scripts/trae_wrapper.py status
```

返回：
- `connected`: 是否连接到 Trae
- `chat_focused`: AI 对话框是否聚焦
- `ai_responding`: AI 是否正在响应

### 等待 AI 响应完成

```bash
python scripts/trae_wrapper.py wait --timeout 60
```

### 激活 AI 对话框

```bash
python scripts/trae_wrapper.py focus
```

### JSON 输出

添加 `--json` 参数获取结构化输出：

```bash
python scripts/trae_wrapper.py chat --text "你好" --json
```

## 常见用法示例

### 与 Trae AI 对话

用户说："帮我问 Trae 如何优化这段代码"

```bash
python scripts/trae_wrapper.py chat --text "如何优化这段代码？" --json
```

然后解析返回的 JSON 获取回复。

### 打开新项目

用户说："用 Trae 打开我的项目"

```bash
python scripts/trae_wrapper.py open-folder --path "C:\Users\xxx\my-project"
```

### 检查 Trae 是否空闲

```bash
python scripts/trae_wrapper.py status --json
```

查看 `ai_responding` 字段。

## 依赖

- Python 3.x
- pywinauto (UIA 后端)
- comtypes

安装依赖：
```bash
pip install pywinauto comtypes
```

## 注意事项

- 确保 Trae IDE 已启动
- AI 对话框需要在 Trae 窗口内可见
- 默认超时时间为 60 秒，可通过 `--timeout` 调整