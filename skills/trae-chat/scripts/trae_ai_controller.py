"""
Trae AI 对话框精准控制脚本
基于 Pywinauto UIA 后端，用于监控和控制 Trae IDE 的 AI 对话框
"""

from typing import Optional, List, Dict, Any
from pywinauto import Desktop, findwindows
from pywinauto.controls.uiawrapper import UIAWrapper
from pywinauto.findwindows import ElementNotFoundError
import time


class TraeAIController:
    """Trae AI 对话框控制器"""
    
    TRAE_WINDOW_TITLE_PATTERN = ".*Trae.*"
    CHAT_INPUT_KEYWORDS = ["Ask a question", "Chat Input", "AI Chat", "Message Input", "询问", "聊天输入"]
    CHAT_CLASS_KEYWORDS = ["chat-input", "ai-input", "chatbox", "message-input"]
    CHAT_INPUT_CLASS_NAMES = [
        "chat-input-v2-input-box-editable",
        "chat-input-input-box-editable",
        "chat-input-box-editable",
        "chat-input-v2-input-box",
    ]
    SEND_BUTTON_CLASS_NAMES = [
        "chat-input-v2-send-button",
        "chat-input-send-button",
    ]
    STOP_BUTTON_CLASS_NAMES = [
        "chat-input-v2-stop-button",
        "chat-input-stop-button",
    ]
    INPUT_CONTROL_TYPES = ["Edit", "Document", "Text"]
    
    # 快捷键定义
    HOTKEYS = {
        "open_folder": "^k^o",      # Ctrl+K Ctrl+O 打开文件夹
        "command_palette": "^+p",   # Ctrl+Shift+P 命令面板
        "new_window": "^+n",        # Ctrl+Shift+N 新窗口
        "close_editor": "^w",       # Ctrl+W 关闭编辑器
    }
    
    def __init__(self, debug: bool = False):
        """
        初始化控制器
        
        Args:
            debug: 是否启用调试模式
        """
        self.debug = debug
        self._app: Optional[UIAWrapper] = None
        self._desktop = Desktop(backend="uia")
    
    def connect_to_trae(self, timeout: int = 10, title_filter: str = None) -> Optional[UIAWrapper]:
        """
        连接到 Trae 窗口
        
        Args:
            timeout: 连接超时时间（秒）
            title_filter: 窗口标题过滤字符串（可选）
            
        Returns:
            Trae 窗口对象，失败返回 None
        """
        try:
            # 尝试获取所有匹配的 Trae 窗口
            windows = findwindows.find_windows(title_re=self.TRAE_WINDOW_TITLE_PATTERN, top_level_only=True)
            
            if not windows:
                if self.debug:
                    print("[错误] 未找到 Trae 窗口，请确保 Trae 已启动")
                return None
            
            # 如果有标题过滤，选择匹配的窗口
            selected_window = None
            if title_filter:
                for win_handle in windows:
                    win = self._desktop.window(handle=win_handle)
                    win_title = win.window_text()
                    if title_filter.lower() in win_title.lower():
                        selected_window = win_handle
                        break
            
            # 否则选择第一个窗口
            if selected_window is None:
                selected_window = windows[0]
            
            self._app = self._desktop.window(handle=selected_window)
            
            if self._app.exists():
                if self.debug:
                    print(f"[成功] 已连接到 Trae 窗口: {self._app.window_text()}")
                return self._app
            return None
        except ElementNotFoundError:
            if self.debug:
                print("[错误] 未找到 Trae 窗口，请确保 Trae 已启动")
            return None
        except Exception as e:
            if self.debug:
                print(f"[错误] 连接 Trae 窗口失败: {e}")
            return None
    
    def list_trae_windows(self) -> List[str]:
        """
        列出所有 Trae 窗口标题
        
        Returns:
            Trae 窗口标题列表
        """
        try:
            windows = findwindows.find_windows(title_re=self.TRAE_WINDOW_TITLE_PATTERN, top_level_only=True)
            titles = []
            for win_handle in windows:
                win = self._desktop.window(handle=win_handle)
                titles.append(win.window_text())
            return titles
        except Exception:
            return []
    
    def get_focused_element(self) -> Optional[UIAWrapper]:
        """
        获取当前系统获得焦点的元素
        
        Returns:
            焦点元素，失败返回 None
        """
        try:
            from pywinauto.uia_element_info import UIAElementInfo
            import comtypes.client
            
            try:
                IUIAutomation = comtypes.client.GetModule('UIAutomationCore.dll')
                automation = comtypes.client.CreateObject(
                    "{ff48dba4-60ef-4201-aa87-54103eef594e}",
                    interface=IUIAutomation.IUIAutomation
                )
                focused_element = automation.GetFocusedElement()
                if focused_element:
                    element_info = UIAElementInfo(focused_element)
                    from pywinauto.controls.uiawrapper import UIAWrapper
                    return UIAWrapper(element_info)
            except Exception as e:
                if self.debug:
                    print(f"[调试] 使用 COM 方式获取焦点失败: {e}")
            
            return None
        except Exception as e:
            if self.debug:
                print(f"[错误] 获取焦点元素失败: {e}")
            return None
    
    def is_focused_element_in_trae(self) -> bool:
        """
        检查当前焦点元素是否在 Trae 窗口内
        
        Returns:
            True 表示焦点在 Trae 窗口内
        """
        try:
            if self._app is None:
                self.connect_to_trae()
            
            if self._app is None:
                return False
            
            trae_process_id = self._app.element_info.process_id
            
            focused = self.get_focused_element()
            if focused is None:
                return False
            
            focused_process_id = focused.element_info.process_id
            
            return focused_process_id == trae_process_id
        except Exception:
            return False
    
    def get_trae_focused_element(self) -> Optional[UIAWrapper]:
        """
        获取 Trae 窗口内部的焦点元素
        
        Returns:
            Trae 窗口内的焦点元素，失败返回 None
        """
        try:
            if self._app is None:
                self.connect_to_trae()
            
            if self._app is None:
                return None
            
            try:
                focused = self._app.get_focus()
                return focused
            except Exception:
                pass
            
            return None
        except Exception:
            return None
    
    def is_ai_chat_focused_in_trae(self) -> bool:
        """
        检测 Trae 窗口内部的 AI 对话框焦点状态
        
        Returns:
            True 表示 AI 对话框在 Trae 内部已获得焦点
        """
        try:
            chat_input = self.find_chat_input()
            if chat_input is None:
                return False
            
            element_info = chat_input.element_info
            class_name = element_info.class_name or ""
            
            class_lower = class_name.lower()
            for chat_class in self.CHAT_INPUT_CLASS_NAMES:
                if chat_class.lower() == class_lower:
                    try:
                        if hasattr(element_info, '_element'):
                            uia_element = element_info._element
                            try:
                                has_focus = uia_element.CurrentHasKeyboardFocus
                                if has_focus:
                                    if self.debug:
                                        print(f"[成功] AI Chat 输入框在 Trae 内部已获得焦点 (HasKeyboardFocus=True)")
                                    return True
                            except Exception:
                                pass
                            
                            try:
                                pattern = uia_element.GetCurrentPattern(10018)
                                if pattern and hasattr(pattern, 'HasFocus') and pattern.HasFocus:
                                    if self.debug:
                                        print(f"[成功] AI Chat 输入框在 Trae 内部已获得焦点 (Pattern)")
                                    return True
                            except Exception:
                                pass
                    except Exception:
                        pass
            
            return False
        except Exception:
            return False
    
    def is_ai_chat_focused(self) -> bool:
        """
        检测 AI 对话框是否获得焦点
        
        判断逻辑：
        1. 获取当前焦点元素
        2. 检查焦点是否在 Trae 窗口内
        3. 检查 control_type 是否为 "Edit" 或 "Document"
        4. 检查 ClassName 是否匹配 AI Chat 输入框特征
        5. 检查元素自身、父级或描述中是否包含 "Chat" 或 "AI" 字样
        
        Returns:
            True 表示 AI 对话框已获得焦点
        """
        try:
            focused_element = self.get_focused_element()
            if focused_element is None:
                return False
            
            element_info = focused_element.element_info
            control_type = element_info.control_type or ""
            name = element_info.name or ""
            class_name = element_info.class_name or ""
            process_id = element_info.process_id
            
            if self.debug:
                print(f"[调试] 焦点元素 - Name: '{name}', ControlType: '{control_type}', ClassName: '{class_name}', PID: {process_id}")
            
            if self._app:
                trae_pid = self._app.element_info.process_id
                if process_id != trae_pid:
                    if self.debug:
                        print(f"[调试] 焦点不在 Trae 窗口内 (焦点PID: {process_id}, Trae PID: {trae_pid})")
                    return False
            
            if control_type not in self.INPUT_CONTROL_TYPES:
                if self.debug:
                    print(f"[调试] 控件类型不匹配: {control_type}")
                return False
            
            class_lower = class_name.lower()
            for chat_class in self.CHAT_INPUT_CLASS_NAMES:
                if chat_class.lower() == class_lower:
                    if self.debug:
                        print(f"[成功] AI Chat 输入框已获得焦点（精准匹配 ClassName: '{class_name}'）")
                    return True
            
            if self._check_chat_keywords(name):
                if self.debug:
                    print("[成功] AI 对话框已获得焦点")
                return True
            
            parent = focused_element.parent()
            max_depth = 5
            depth = 0
            
            while parent and depth < max_depth:
                try:
                    parent_info = parent.element_info
                    parent_name = parent_info.name or ""
                    parent_class = parent_info.class_name or ""
                    
                    if self.debug:
                        print(f"[调试] 父级层级{depth+1} - Name: '{parent_name}', ClassName: '{parent_class}'")
                    
                    name_match = self._check_chat_keywords(parent_name)
                    class_match = self._check_class_keywords(parent_class)
                    
                    if name_match or class_match:
                        match_source = "Name" if name_match else "ClassName"
                        match_value = parent_name if name_match else parent_class
                        if self.debug:
                            print(f"[成功] 在父级元素{match_source}中发现 AI 对话框特征: '{match_value}'")
                        return True
                    
                    parent = parent.parent()
                    depth += 1
                except Exception:
                    break
            
            if self.debug:
                print("[调试] 未检测到 AI 对话框焦点")
            return False
            
        except Exception as e:
            if self.debug:
                print(f"[错误] 焦点检测异常: {e}")
            return False
    
    def _check_chat_keywords(self, text: str) -> bool:
        """
        检查文本是否包含 AI 对话框相关关键词
        
        Args:
            text: 待检查的文本
            
        Returns:
            True 表示包含关键词
        """
        if not text or not text.strip():
            return False
        text_lower = text.lower()
        return any(kw.lower() in text_lower for kw in self.CHAT_INPUT_KEYWORDS)
    
    def _check_class_keywords(self, class_name: str) -> bool:
        """
        检查 ClassName 是否包含 AI 对话框相关关键词（精准匹配）
        
        Args:
            class_name: 待检查的类名
            
        Returns:
            True 表示包含关键词
        """
        if not class_name or not class_name.strip():
            return False
        class_lower = class_name.lower()
        classes = class_lower.split()
        return any(kw.lower() in classes for kw in self.CHAT_CLASS_KEYWORDS)
    
    def find_chat_input(self, root: Optional[UIAWrapper] = None) -> Optional[UIAWrapper]:
        """
        递归搜索 AI 对话框输入框
        
        Args:
            root: 搜索的根节点，默认为 Trae 窗口
            
        Returns:
            输入框元素，未找到返回 None
        """
        if root is None:
            if self._app is None:
                self.connect_to_trae()
            root = self._app
        
        if root is None:
            return None
        
        return self._recursive_find_input(root, depth=0, max_depth=15)
    
    def _recursive_find_input(self, element: UIAWrapper, depth: int, max_depth: int) -> Optional[UIAWrapper]:
        """
        递归遍历 UI 树查找输入框
        
        Args:
            element: 当前元素
            depth: 当前深度
            max_depth: 最大搜索深度
            
        Returns:
            找到的输入框元素
        """
        if depth > max_depth:
            return None
        
        try:
            element_info = element.element_info
            control_type = element_info.control_type or ""
            name = element_info.name or ""
            automation_id = element_info.automation_id or ""
            class_name = element_info.class_name or ""
            
            if depth > 0 and control_type == "Edit":
                class_lower = class_name.lower()
                for chat_class in self.CHAT_INPUT_CLASS_NAMES:
                    if chat_class.lower() == class_lower:
                        if self.debug:
                            print(f"[发现] 找到 AI Chat 输入框（精准匹配） - ClassName: '{class_name}'")
                        return element
            
            try:
                children = element.children()
                for child in children:
                    result = self._recursive_find_input(child, depth + 1, max_depth)
                    if result is not None:
                        return result
            except Exception:
                pass
            
            return None
            
        except Exception as e:
            if self.debug and depth == 0:
                print(f"[错误] 递归搜索异常: {e}")
            return None
    
    def focus_chat_input(self) -> bool:
        """
        将焦点设置到 AI 对话框输入框
        
        Returns:
            True 表示成功设置焦点
        """
        try:
            if self._app is None or not self._app.exists():
                self.connect_to_trae()
            
            if self._app is None:
                if self.debug:
                    print("[错误] 无法连接到 Trae 窗口")
                return False
            
            if self.is_ai_chat_focused():
                if self.debug:
                    print("[信息] AI 对话框已获得焦点，无需操作")
                return True
            
            chat_input = self.find_chat_input()
            
            if chat_input is None:
                if self.debug:
                    print("[警告] 未找到 AI 对话框输入框，尝试激活 Trae 窗口")
                self._app.set_focus()
                time.sleep(0.5)
                chat_input = self.find_chat_input()
            
            if chat_input is not None:
                try:
                    try:
                        if self._app:
                            self._app.set_focus()
                            time.sleep(0.2)
                    except Exception:
                        pass
                    
                    chat_input = self.find_chat_input()
                    if chat_input is None:
                        if self.debug:
                            print("[警告] 重新搜索输入框失败")
                        return False
                    
                    try:
                        chat_input.set_focus()
                        if self.debug:
                            print("[成功] 已将焦点设置到 AI 对话框 (set_focus)")
                        return True
                    except Exception as e1:
                        if self.debug:
                            print(f"[调试] set_focus 失败: {e1}")
                        
                        try:
                            element_info = chat_input.element_info
                            if hasattr(element_info, '_element'):
                                uia_element = element_info._element
                                uia_element.SetFocus()
                                if self.debug:
                                    print("[成功] 已将焦点设置到 AI 对话框 (UIA SetFocus)")
                                return True
                        except Exception as e2:
                            if self.debug:
                                print(f"[调试] UIA SetFocus 失败: {e2}")
                        
                        try:
                            chat_input.click_input()
                            if self.debug:
                                print("[成功] 已将焦点设置到 AI 对话框 (click_input)")
                            return True
                        except Exception as e3:
                            if self.debug:
                                print(f"[调试] click_input 失败: {e3}")
                        
                        return False
                            
                except Exception as e:
                    if self.debug:
                        print(f"[错误] 焦点设置异常: {e}")
                    return False
            else:
                if self.debug:
                    print("[失败] 无法定位 AI 对话框输入框")
                return False
                
        except Exception as e:
            if self.debug:
                print(f"[错误] 设置焦点失败: {e}")
            return False
    
    def send_text_to_chat(self, text: str) -> bool:
        """
        向 AI 对话框发送文本
        
        Args:
            text: 要发送的文本
            
        Returns:
            True 表示成功发送
        """
        try:
            chat_input = self.find_chat_input()
            if chat_input is None:
                if self.debug:
                    print("[错误] 未找到 AI 对话框输入框")
                return False
            
            try:
                chat_input.set_focus()
                time.sleep(0.2)
            except Exception:
                pass
            
            try:
                element_info = chat_input.element_info
                if hasattr(element_info, '_element'):
                    uia_element = element_info._element
                    
                    try:
                        import comtypes.client
                        IUIAutomation = comtypes.client.GetModule('UIAutomationCore.dll')
                        value_pattern = uia_element.GetCurrentPattern(IUIAutomation.UIA_ValuePatternId)
                        if value_pattern:
                            value_pattern.SetValue(text)
                            if self.debug:
                                print(f"[成功] 已通过 UIA ValuePattern 输入文本: '{text}'")
                            return True
                    except Exception as e1:
                        if self.debug:
                            print(f"[调试] UIA ValuePattern 失败: {e1}")
            except Exception as e:
                if self.debug:
                    print(f"[调试] UIA 方式失败: {e}")
            
            try:
                import ctypes
                from ctypes import wintypes, Structure, POINTER, sizeof, byref, Union
                
                user32 = ctypes.windll.user32
                
                class KEYBDINPUT(Structure):
                    _fields_ = [
                        ("wVk", wintypes.WORD),
                        ("wScan", wintypes.WORD),
                        ("dwFlags", wintypes.DWORD),
                        ("time", wintypes.DWORD),
                        ("dwExtraInfo", POINTER(wintypes.ULONG)),
                    ]
                
                class INPUT(Structure):
                    _fields_ = [
                        ("type", wintypes.DWORD),
                        ("ki", KEYBDINPUT),
                        ("padding", wintypes.BYTE * 8),
                    ]
                
                INPUT_KEYBOARD = 1
                KEYEVENTF_UNICODE = 0x0004
                KEYEVENTF_KEYUP = 0x0002
                
                inputs = (INPUT * (len(text) * 2))()
                for i, char in enumerate(text):
                    idx = i * 2
                    inputs[idx].type = INPUT_KEYBOARD
                    inputs[idx].ki.wVk = 0
                    inputs[idx].ki.wScan = ord(char)
                    inputs[idx].ki.dwFlags = KEYEVENTF_UNICODE
                    inputs[idx].ki.time = 0
                    inputs[idx].ki.dwExtraInfo = None
                    
                    inputs[idx + 1].type = INPUT_KEYBOARD
                    inputs[idx + 1].ki.wVk = 0
                    inputs[idx + 1].ki.wScan = ord(char)
                    inputs[idx + 1].ki.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP
                    inputs[idx + 1].ki.time = 0
                    inputs[idx + 1].ki.dwExtraInfo = None
                
                user32.SendInput(len(inputs), byref(inputs), sizeof(INPUT))
                
                if self.debug:
                    print(f"[成功] 已通过 SendInput 输入文本: '{text}'")
                return True
            except Exception as e2:
                if self.debug:
                    print(f"[调试] SendInput 方式失败: {e2}")
            
            try:
                import pywinauto.keyboard as keyboard
                keyboard.send_keys(text, pause=0.05)
                if self.debug:
                    print(f"[成功] 已通过键盘输入文本: '{text}'")
                return True
            except Exception as e3:
                if self.debug:
                    print(f"[调试] 键盘输入失败: {e3}")
            
            try:
                chat_input.type_keys(text, pause=0.05)
                if self.debug:
                    print(f"[成功] 已通过 type_keys 输入文本: '{text}'")
                return True
            except Exception as e4:
                if self.debug:
                    print(f"[调试] type_keys 失败: {e4}")
            
            if self.debug:
                print("[失败] 所有输入方式均失败")
            return False
                
        except Exception as e:
            if self.debug:
                print(f"[错误] 发送文本失败: {e}")
            return False
    
    def send_enter(self) -> bool:
        """
        发送回车键
        
        Returns:
            True 表示成功发送
        """
        try:
            import ctypes
            from ctypes import wintypes, Structure, POINTER, sizeof, byref
            
            user32 = ctypes.windll.user32
            
            class KEYBDINPUT(Structure):
                _fields_ = [
                    ("wVk", wintypes.WORD),
                    ("wScan", wintypes.WORD),
                    ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD),
                    ("dwExtraInfo", POINTER(wintypes.ULONG)),
                ]
            
            class INPUT(Structure):
                _fields_ = [
                    ("type", wintypes.DWORD),
                    ("ki", KEYBDINPUT),
                    ("padding", wintypes.BYTE * 8),
                ]
            
            INPUT_KEYBOARD = 1
            KEYEVENTF_KEYUP = 0x0002
            VK_RETURN = 0x0D
            
            inputs = (INPUT * 2)()
            
            inputs[0].type = INPUT_KEYBOARD
            inputs[0].ki.wVk = VK_RETURN
            inputs[0].ki.wScan = 0
            inputs[0].ki.dwFlags = 0
            inputs[0].ki.time = 0
            inputs[0].ki.dwExtraInfo = None
            
            inputs[1].type = INPUT_KEYBOARD
            inputs[1].ki.wVk = VK_RETURN
            inputs[1].ki.wScan = 0
            inputs[1].ki.dwFlags = KEYEVENTF_KEYUP
            inputs[1].ki.time = 0
            inputs[1].ki.dwExtraInfo = None
            
            user32.SendInput(2, byref(inputs), sizeof(INPUT))
            
            if self.debug:
                print("[成功] 已发送回车键")
            return True
            
        except Exception as e:
            if self.debug:
                print(f"[错误] 发送回车失败: {e}")
            return False
    
    def find_send_button(self) -> Optional[UIAWrapper]:
        """
        查找发送按钮
        
        Returns:
            发送按钮元素，未找到返回 None
        """
        try:
            if self._app is None:
                self.connect_to_trae()
            
            if self._app is None:
                return None
            
            return self._find_button_by_class(self._app, self.SEND_BUTTON_CLASS_NAMES, depth=0, max_depth=15)
        except Exception:
            return None
    
    def find_stop_button(self) -> Optional[UIAWrapper]:
        """
        查找停止按钮
        
        Returns:
            停止按钮元素，未找到返回 None
        """
        try:
            if self._app is None:
                self.connect_to_trae()
            
            if self._app is None:
                return None
            
            return self._find_button_by_class(self._app, self.STOP_BUTTON_CLASS_NAMES, depth=0, max_depth=15)
        except Exception:
            return None
    
    def _find_button_by_class(self, element: UIAWrapper, class_names: list, depth: int, max_depth: int) -> Optional[UIAWrapper]:
        """
        递归查找按钮
        
        Args:
            element: 当前元素
            class_names: 目标类名列表
            depth: 当前深度
            max_depth: 最大搜索深度
            
        Returns:
            找到的按钮元素
        """
        if depth > max_depth:
            return None
        
        try:
            element_info = element.element_info
            control_type = element_info.control_type or ""
            class_name = element_info.class_name or ""
            
            if control_type == "Button":
                class_lower = class_name.lower()
                for target_class in class_names:
                    if target_class.lower() == class_lower:
                        return element
            
            try:
                children = element.children()
                for child in children:
                    result = self._find_button_by_class(child, class_names, depth + 1, max_depth)
                    if result is not None:
                        return result
            except Exception:
                pass
            
            return None
        except Exception:
            return None
    
    def is_ai_responding(self) -> bool:
        """
        检测 AI 是否正在响应
        
        Returns:
            True 表示 AI 正在响应（流输出中）
        """
        try:
            stop_button = self.find_stop_button()
            if stop_button is not None:
                if self.debug:
                    print("[信息] AI 正在响应中...")
                return True
            
            send_button = self.find_send_button()
            if send_button is not None:
                class_name = send_button.element_info.class_name or ""
                if "disabled" in class_name.lower():
                    if self.debug:
                        print("[信息] AI 正在响应中（发送按钮禁用）...")
                    return True
            
            if self.debug:
                print("[信息] AI 响应已完成")
            return False
        except Exception:
            return False
    
    def wait_for_ai_response_complete(self, timeout: int = 60, poll_interval: float = 0.5) -> bool:
        """
        等待 AI 响应完成
        
        Args:
            timeout: 超时时间（秒）
            poll_interval: 轮询间隔（秒）
            
        Returns:
            True 表示响应完成，False 表示超时
        """
        import time
        start_time = time.time()
        
        if self.debug:
            print("[信息] 等待 AI 响应完成...")
        
        while time.time() - start_time < timeout:
            if not self.is_ai_responding():
                if self.debug:
                    print("[成功] AI 响应已完成")
                return True
            
            time.sleep(poll_interval)
        
        if self.debug:
            print(f"[警告] 等待 AI 响应超时（{timeout}秒）")
        return False
    
    def get_chat_messages(self) -> list:
        """
        获取聊天信息
        
        Returns:
            聊天消息列表
        """
        messages = []
        
        try:
            if self._app is None:
                self.connect_to_trae()
            
            if self._app is None:
                return messages
            
            # 等待一小段时间，确保消息已经加载
            import time
            time.sleep(1.0)
            
            messages = self._find_chat_messages(self._app, depth=0, max_depth=15)
            
            # 过滤和排序消息
            filtered_messages = []
            for msg in messages:
                content = msg.get('content', '').strip()
                depth = msg.get('depth', 0)
                
                # 排除窗口标题、短消息和搜索历史
                if (content and 
                    len(content) > 5 and 
                    depth >= 13 and  # 只保留深度在13及以上的元素，这些通常是聊天消息
                    not content.endswith(' - Trae') and
                    not content.startswith('在工作区搜索') and
                    not content.startswith('Search workspace') and
                    not content.startswith('Find root') and
                    not content.startswith('Locate PC-Agent') and
                    not content.startswith('Terminal input') and
                    not content.startswith('$') and
                    not content.startswith('pip install') and
                    not content.endswith('.py') and
                    not content.endswith('.json') and
                    not content.endswith('.md') and
                    not '\\' in content and  # 排除包含路径的内容
                    not content.isdigit() and  # 排除纯数字
                    not content in ['IDE', 'MobileAgent-main', '搜索', '资源管理器', '与 AI 对话', 'Ctrl', '+', 'U', 'Editor 内 AI 编码', 'I', 'SOLO Coder', '异常打断', 'Builder', 'Thought', '已切换到新请求', '待办', '已完成', '在沙箱中', '命令运行中', '...', '任务完成', '个文件待审查', '等待发送...', '您正在与 Builder 聊天', '检索可运行子项目与启动方式', '安装 PC-Agent 依赖', '检查并提示填写配置密钥', '当前套餐暂不支持本次对话，请升级至 Pro 方案后使用。', 'test2gateb48578']):
                    filtered_messages.append(msg)
            
            # 按深度排序，通常深度在13-14的是聊天消息
            filtered_messages.sort(key=lambda x: x.get('depth', 0), reverse=True)
            
            # 去重
            unique_messages = []
            seen_content = set()
            for msg in filtered_messages:
                content = msg.get('content', '')
                if content not in seen_content:
                    seen_content.add(content)
                    unique_messages.append(msg)
            
            if self.debug:
                print(f"[信息] 找到 {len(unique_messages)} 条聊天消息")
            
            return unique_messages
        except Exception as e:
            if self.debug:
                print(f"[错误] 获取聊天信息失败: {e}")
        
        return messages
    
    def _find_chat_messages(self, element: UIAWrapper, depth: int, max_depth: int) -> list:
        """
        递归查找聊天消息元素
        
        Args:
            element: 当前元素
            depth: 当前深度
            max_depth: 最大搜索深度
            
        Returns:
            消息列表
        """
        messages = []
        
        if depth > max_depth:
            return messages
        
        try:
            element_info = element.element_info
            control_type = element_info.control_type or ""
            class_name = element_info.class_name or ""
            name = element_info.name or ""
            
            # 查找聊天消息相关元素
            if control_type == "Text" and name and len(name) > 1:
                messages.append({
                    "type": control_type.lower(),
                    "content": name,
                    "class_name": class_name,
                    "depth": depth
                })
            
            try:
                children = element.children()
                for child in children:
                    child_messages = self._find_chat_messages(child, depth + 1, max_depth)
                    messages.extend(child_messages)
            except Exception:
                pass
            
        except Exception:
            pass
        
        return messages
    
    def print_ui_tree(self, root: Optional[UIAWrapper] = None, depth: int = 0, max_depth: int = 10) -> None:
        """
        打印 UI 树结构（调试用）
        
        Args:
            root: 根节点，默认为 Trae 窗口
            depth: 当前深度
            max_depth: 最大打印深度
        """
        if root is None:
            if self._app is None:
                self.connect_to_trae()
            root = self._app
        
        if root is None or depth > max_depth:
            return
        
        try:
            element_info = root.element_info
            indent = "  " * depth
            
            name = element_info.name or "(无名称)"
            control_type = element_info.control_type or "(未知)"
            automation_id = element_info.automation_id or "(无ID)"
            class_name = element_info.class_name or "(无类名)"
            rect = element_info.rectangle
            
            print(f"{indent}├─ [{control_type}] Name: '{name}'")
            print(f"{indent}│  AutomationId: '{automation_id}'")
            print(f"{indent}│  ClassName: '{class_name}'")
            print(f"{indent}│  Rect: {rect}")
            
            try:
                children = root.children()
                for child in children:
                    self.print_ui_tree(child, depth + 1, max_depth)
            except Exception:
                pass
                
        except Exception as e:
            print(f"[错误] 打印 UI 树异常: {e}")
    
    def print_focused_element_info(self) -> None:
        """
        打印当前焦点元素的所有属性（调试用）
        """
        try:
            focused = self.get_focused_element()
            if focused is None:
                print("[信息] 当前没有元素获得焦点")
                return
            
            element_info = focused.element_info
            
            print("=" * 60)
            print("当前焦点元素属性")
            print("=" * 60)
            print(f"Name:           '{element_info.name or '(无)'}'")
            print(f"ControlType:    '{element_info.control_type or '(无)'}'")
            print(f"AutomationId:   '{element_info.automation_id or '(无)'}'")
            print(f"ClassName:      '{element_info.class_name or '(无)'}'")
            print(f"Rect:           {element_info.rectangle}")
            print(f"Enabled:        {element_info.enabled}")
            print(f"Visible:        {element_info.visible}")
            print(f"ProcessId:      {element_info.process_id}")
            print(f"RuntimeId:      {element_info.runtime_id}")
            print("=" * 60)
            
            print("\n父级元素链:")
            parent = focused.parent()
            depth = 0
            while parent and depth < 5:
                try:
                    parent_info = parent.element_info
                    print(f"  {'↑' * (depth + 1)} [{parent_info.control_type}] '{parent_info.name or '(无名称)'}'")
                    parent = parent.parent()
                    depth += 1
                except Exception:
                    break
            
        except Exception as e:
            print(f"[错误] 打印焦点元素信息失败: {e}")

    def send_hotkey(self, hotkey: str) -> bool:
        """
        发送快捷键
        
        Args:
            hotkey: 快捷键字符串，如 "^k^o" 表示 Ctrl+K Ctrl+O
            
        Returns:
            True 表示成功发送
        """
        try:
            if self._app is None or not self._app.exists():
                self.connect_to_trae()
            
            if self._app is None:
                if self.debug:
                    print("[错误] 无法连接到 Trae 窗口")
                return False
            
            # 激活窗口
            self._app.set_focus()
            time.sleep(0.2)
            
            # 使用 pywinauto 发送快捷键
            import pywinauto.keyboard as keyboard
            keyboard.send_keys(hotkey, pause=0.05)
            
            if self.debug:
                print(f"[成功] 已发送快捷键: {hotkey}")
            return True
            
        except Exception as e:
            if self.debug:
                print(f"[错误] 发送快捷键失败: {e}")
            return False
    
    def open_folder_dialog(self) -> bool:
        """
        打开文件夹选择对话框
        
        Returns:
            True 表示成功触发打开文件夹对话框
        """
        return self.send_hotkey(self.HOTKEYS["open_folder"])
    
    def open_folder(self, folder_path: str) -> bool:
        """
        打开指定的文件夹
        
        Args:
            folder_path: 文件夹路径
            
        Returns:
            True 表示成功打开
        """
        try:
            import os
            if not os.path.isdir(folder_path):
                if self.debug:
                    print(f"[错误] 文件夹不存在: {folder_path}")
                return False
            
            # 发送打开文件夹快捷键
            if not self.open_folder_dialog():
                return False
            
            time.sleep(0.5)
            
            # 输入文件夹路径
            import ctypes
            from ctypes import wintypes, Structure, POINTER, sizeof, byref
            
            user32 = ctypes.windll.user32
            
            class KEYBDINPUT(Structure):
                _fields_ = [
                    ("wVk", wintypes.WORD),
                    ("wScan", wintypes.WORD),
                    ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD),
                    ("dwExtraInfo", POINTER(wintypes.ULONG)),
                ]
            
            class INPUT(Structure):
                _fields_ = [
                    ("type", wintypes.DWORD),
                    ("ki", KEYBDINPUT),
                    ("padding", wintypes.BYTE * 8),
                ]
            
            INPUT_KEYBOARD = 1
            KEYEVENTF_UNICODE = 0x0004
            KEYEVENTF_KEYUP = 0x0002
            
            # 输入路径
            inputs = (INPUT * (len(folder_path) * 2))()
            for i, char in enumerate(folder_path):
                idx = i * 2
                inputs[idx].type = INPUT_KEYBOARD
                inputs[idx].ki.wVk = 0
                inputs[idx].ki.wScan = ord(char)
                inputs[idx].ki.dwFlags = KEYEVENTF_UNICODE
                inputs[idx].ki.time = 0
                inputs[idx].ki.dwExtraInfo = None
                
                inputs[idx + 1].type = INPUT_KEYBOARD
                inputs[idx + 1].ki.wVk = 0
                inputs[idx + 1].ki.wScan = ord(char)
                inputs[idx + 1].ki.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP
                inputs[idx + 1].ki.time = 0
                inputs[idx + 1].ki.dwExtraInfo = None
            
            user32.SendInput(len(inputs), byref(inputs), sizeof(INPUT))
            
            time.sleep(0.3)
            
            # 按回车确认
            self.send_enter()
            
            if self.debug:
                print(f"[成功] 已打开文件夹: {folder_path}")
            return True
            
        except Exception as e:
            if self.debug:
                print(f"[错误] 打开文件夹失败: {e}")
            return False
    
    def get_current_project(self) -> Optional[str]:
        """
        获取当前打开的项目名称
        
        Returns:
            项目名称，失败返回 None
        """
        try:
            if self._app is None:
                self.connect_to_trae()
            
            if self._app is None:
                return None
            
            title = self._app.window_text()
            # 窗口标题格式: "文件名 - 项目名 - Trae CN [管理员]"
            parts = title.split(" - ")
            if len(parts) >= 2:
                return parts[1].strip()
            
            return None
        except Exception:
            return None


def main():
    """主函数 - 演示脚本功能"""
    controller = TraeAIController(debug=True)
    
    print("\n" + "=" * 60)
    print("Trae AI 对话框控制脚本")
    print("=" * 60)
    
    print("\n[步骤 1] 连接到 Trae 窗口...")
    if controller.connect_to_trae() is None:
        print("[失败] 请确保 Trae IDE 已启动")
        return
    
    print("\n[步骤 2] 检测当前焦点状态...")
    is_focused = controller.is_ai_chat_focused()
    print(f"系统焦点状态: {'已激活' if is_focused else '未激活'}")
    
    is_focused_in_trae = controller.is_ai_chat_focused_in_trae()
    print(f"Trae 内部焦点状态: {'已激活' if is_focused_in_trae else '未激活'}")
    
    print("\n[步骤 3] 打印当前焦点元素信息...")
    controller.print_focused_element_info()
    
    print("\n[步骤 4] 尝试定位并激活 AI 对话框...")
    success = controller.focus_chat_input()
    print(f"操作结果: {'成功' if success else '失败'}")
    
    print("\n[步骤 5] 再次检测焦点状态...")
    is_focused_after = controller.is_ai_chat_focused()
    print(f"系统焦点状态: {'已激活' if is_focused_after else '未激活'}")
    
    is_focused_in_trae_after = controller.is_ai_chat_focused_in_trae()
    print(f"Trae 内部焦点状态: {'已激活' if is_focused_in_trae_after else '未激活'}")
    
    if is_focused_in_trae_after:
        print("\n[步骤 6] 向 AI 对话框输入文本...")
        text_sent = controller.send_text_to_chat("你好")
        print(f"输入结果: {'成功' if text_sent else '失败'}")
        
        if text_sent:
            print("\n[步骤 7] 发送回车键...")
            import time
            time.sleep(0.3)
            enter_sent = controller.send_enter()
            print(f"回车发送结果: {'成功' if enter_sent else '失败'}")
            
            if enter_sent:
                print("\n[步骤 8] 等待 AI 响应完成...")
                response_complete = controller.wait_for_ai_response_complete(timeout=60)
                
                if response_complete:
                    print("\n[步骤 9] 获取聊天信息...")
                    messages = controller.get_chat_messages()
                    
                    if messages:
                        print(f"\n找到 {len(messages)} 条聊天消息:")
                        print("-" * 60)
                        for i, msg in enumerate(messages, 1):
                            print(f"\n[消息 {i}] 类型: {msg['type']}")
                            print(f"内容: {msg['content'][:300]}{'...' if len(msg['content']) > 300 else ''}")
                    else:
                        print("[信息] 未找到聊天消息")
                else:
                    print("[警告] AI 响应超时")


if __name__ == "__main__":
    main()
