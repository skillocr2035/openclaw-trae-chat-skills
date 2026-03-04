"""
Trae Chat Wrapper for OpenClaw
提供简洁的命令行接口来控制 Trae AI 对话框
"""

import sys
import io
import json
import argparse
from pathlib import Path

# 修复 Windows 控制台编码问题
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 添加脚本目录到路径
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))

from trae_ai_controller import TraeAIController


def main():
    parser = argparse.ArgumentParser(description="Trae AI 对话框控制工具")
    parser.add_argument("action", choices=[
        "connect", "focus", "send", "chat", "status", "messages", "wait", "tree", "windows"
    ], help="操作类型")
    parser.add_argument("--text", "-t", help="要发送的文本")
    parser.add_argument("--timeout", type=int, default=60, help="超时时间(秒)")
    parser.add_argument("--debug", "-d", action="store_true", help="启用调试模式")
    parser.add_argument("--json", "-j", action="store_true", help="JSON 输出格式")
    parser.add_argument("--window", "-w", help="窗口标题过滤字符串")
    
    args = parser.parse_args()
    
    controller = TraeAIController(debug=args.debug)
    result = {"success": False, "action": args.action}
    
    try:
        if args.action == "windows":
            titles = controller.list_trae_windows()
            result["success"] = True
            result["windows"] = titles
            result["count"] = len(titles)
        
        elif args.action == "connect":
            window = controller.connect_to_trae(timeout=args.timeout, title_filter=args.window)
            result["success"] = window is not None
            result["message"] = "已连接到 Trae 窗口" if result["success"] else "无法连接到 Trae 窗口"
            if result["success"]:
                result["window_title"] = window.window_text()
        
        elif args.action == "focus":
            controller.connect_to_trae(title_filter=args.window)
            success = controller.focus_chat_input()
            result["success"] = success
            result["message"] = "已激活 AI 对话框" if success else "无法激活 AI 对话框"
        
        elif args.action == "send":
            if not args.text:
                result["error"] = "请使用 --text 指定要发送的文本"
            else:
                controller.connect_to_trae(title_filter=args.window)
                controller.focus_chat_input()
                success = controller.send_text_to_chat(args.text)
                result["success"] = success
                result["message"] = f"已发送文本: {args.text}" if success else "发送文本失败"
        
        elif args.action == "chat":
            if not args.text:
                result["error"] = "请使用 --text 指定要发送的消息"
            else:
                controller.connect_to_trae(title_filter=args.window)
                controller.focus_chat_input()
                if controller.send_text_to_chat(args.text):
                    import time
                    time.sleep(0.3)
                    controller.send_enter()
                    controller.wait_for_ai_response_complete(timeout=args.timeout)
                    messages = controller.get_chat_messages()
                    result["success"] = True
                    result["messages"] = messages
                    result["message"] = f"收到 {len(messages)} 条消息"
                else:
                    result["error"] = "发送文本失败"
        
        elif args.action == "status":
            controller.connect_to_trae(title_filter=args.window)
            result["connected"] = controller._app is not None
            result["window_title"] = controller._app.window_text() if controller._app else None
            result["chat_focused"] = controller.is_ai_chat_focused()
            result["ai_responding"] = controller.is_ai_responding()
            result["success"] = True
        
        elif args.action == "messages":
            controller.connect_to_trae(title_filter=args.window)
            messages = controller.get_chat_messages()
            result["success"] = True
            result["messages"] = messages
            result["count"] = len(messages)
        
        elif args.action == "wait":
            controller.connect_to_trae(title_filter=args.window)
            success = controller.wait_for_ai_response_complete(timeout=args.timeout)
            result["success"] = success
            result["message"] = "AI 响应完成" if success else f"等待超时 ({args.timeout}秒)"
        
        elif args.action == "tree":
            controller.connect_to_trae(title_filter=args.window)
            print("UI 树结构:")
            controller.print_ui_tree(max_depth=10)
            result["success"] = True
    
    except Exception as e:
        result["error"] = str(e)
    
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if "error" in result:
            print(f"[错误] {result['error']}")
        elif "message" in result:
            print(f"[{'成功' if result['success'] else '失败'}] {result['message']}")
            if "messages" in result:
                print("\n聊天消息:")
                for i, msg in enumerate(result["messages"], 1):
                    content = msg.get("content", "")
                    print(f"  [{i}] {content[:100]}{'...' if len(content) > 100 else ''}")
            if "windows" in result:
                print("\nTrae 窗口列表:")
                for i, title in enumerate(result["windows"], 1):
                    print(f"  [{i}] {title}")
    
    return 0 if result["success"] else 1


if __name__ == "__main__":
    sys.exit(main())