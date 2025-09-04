import customtkinter as ctk
import toml
import os
import subprocess
import psutil
from typing import Dict
import keyboard
import pystray
from PIL import Image, ImageDraw, ImageTk
import threading
import time
from config_editor import ConfigEditor

class AppLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("应用启动器")
        self.geometry("1000x700")
        # 初始化主题设置
        self.theme_settings = {
            'mode': 'dark',
            'color_theme': 'blue'
        }

        # 加载配置
        self.load_config()

        # 应用主题设置
        ctk.set_appearance_mode(self.theme_settings['mode'])
        ctk.set_default_color_theme(self.theme_settings['color_theme'])

        # 设置窗口图标
        self.set_window_icon()

        # 设置全局快捷键
        self.setup_hotkeys()

        # 创建UI
        self.create_widgets()

        # 窗口默认隐藏
        self.withdraw()

        # 创建系统托盘图标
        self.create_tray_icon()

    def set_window_icon(self):
        """设置窗口图标"""
        icon_path = os.path.join(os.path.dirname(__file__), 'icon.png')
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
                self.after(300, lambda: self.iconphoto(False, ImageTk.PhotoImage(file=icon_path)))
            except:
                pass

    def setup_hotkeys(self):
        """设置全局快捷键"""
        try:
            # 移除旧快捷键
            keyboard.remove_hotkey('ctrl+alt+a')
            keyboard.remove_hotkey('ctrl+alt+t')
        except:
            pass

        # 注册新快捷键
        keyboard.add_hotkey(
            self.hotkey_settings['show_window'],
            self.toggle_window
        )
        keyboard.add_hotkey(
            self.hotkey_settings['toggle_theme'],
            self.toggle_theme
        )

    def toggle_theme(self):
        """切换主题模式"""
        modes = ['light', 'dark', 'system']
        current_index = modes.index(self.theme_settings['mode'])
        new_index = (current_index + 1) % len(modes)
        self.theme_settings['mode'] = modes[new_index]
        ctk.set_appearance_mode(self.theme_settings['mode'])
        self.save_config()

    def load_config(self):
        """加载配置"""
        self.config_path = os.path.join(os.path.dirname(__file__), 'config.toml')
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = toml.load(f)
                self.apps: Dict[str, Dict] = self.config.get('apps', {})

                # 加载主题设置
                if 'theme' in self.config:
                    self.theme_settings = self.config['theme']

                # 加载快捷键设置
                self.hotkey_settings = self.config.get('hotkeys', {
                    'show_window': 'ctrl+alt+a',
                    'toggle_theme': 'ctrl+alt+t'
                })

        except FileNotFoundError:
            self.config = {
                'apps': {},
                'tray_icon': 'default',
                'hotkeys': {
                    'show_window': 'ctrl+alt+a',
                    'toggle_theme': 'ctrl+alt+t'
                }
            }
            self.apps = {}

    def save_config(self):
        """保存配置"""
        self.config['theme'] = self.theme_settings
        self.config['hotkeys'] = self.hotkey_settings
        with open(self.config_path, 'w', encoding='utf-8') as f:
            toml.dump(self.config, f)
        self.refresh_apps()

    def create_tray_icon(self):
        """创建系统托盘图标"""
        icon_path = self.config.get('tray_icon', 'default')

        if icon_path != 'default' and os.path.exists(icon_path):
            image = Image.open(icon_path).resize((64, 64))
        else:
            image = Image.new('RGB', (64, 64), (40, 40, 40))
            draw = ImageDraw.Draw(image)
            draw.ellipse((10, 10, 54, 54), fill=(70, 130, 200))
            draw.text((22, 22), "AL", fill="white")

        menu = pystray.Menu(
            pystray.MenuItem('显示', self.show_window),
            pystray.MenuItem('编辑配置', self.open_config_editor),
            pystray.MenuItem('退出', self.quit_app)
        )
        self.tray_icon = pystray.Icon("app_launcher", image, "应用启动器", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def open_config_editor(self):
        """打开配置编辑器"""
        ConfigEditor(self)

    def show_about(self):
        """显示关于窗口"""
        about = ctk.CTkToplevel(self)
        about.title("关于")
        about.geometry("400x300")
        about.transient(self)
        about.grab_set()

        # 设置图标
        icon_path = os.path.join(os.path.dirname(__file__), 'icon.png')
        if os.path.exists(icon_path):
            try:
                about.iconbitmap(icon_path)
            except:
                pass

        ctk.CTkLabel(
            about,
            text="应用启动器\n版本 1.0\n\n作者: Your Name",
            font=("Arial", 14),
            justify="center"
        ).pack(expand=True, pady=20)

        ctk.CTkButton(
            about,
            text="确定",
            command=about.destroy
        ).pack(pady=10)

    def show_window(self):
        """显示主窗口"""
        if not self.winfo_exists():
            return

        self.deiconify()
        self.lift()
        self.update_app_cards()

    def quit_app(self):
        """退出应用程序"""
        self.tray_icon.stop()
        keyboard.remove_hotkey('ctrl+alt+a')
        self.destroy()
        self.quit()

    def toggle_window(self):
        """切换窗口显示状态"""
        if not self.winfo_exists():
            return

        if self.winfo_viewable():
            self.withdraw()
        else:
            self.show_window()

    def create_widgets(self):
        """创建界面组件"""
        # 自定义标题栏
        self.title_bar = ctk.CTkFrame(self, height=40, corner_radius=0)
        self.title_bar.pack(fill="x", padx=0, pady=0)

        # 标题
        ctk.CTkLabel(
            self.title_bar,
            text="应用启动器",
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=10)

        # 文件菜单按钮
        file_btn = ctk.CTkButton(
            self.title_bar,
            text="文件",
            width=60,
            height=30,
            fg_color="transparent",
            command=self.show_file_menu
        )
        file_btn.pack(side="left", padx=5)

        # 主题菜单按钮
        theme_btn = ctk.CTkButton(
            self.title_bar,
            text="主题",
            width=60,
            height=30,
            fg_color="transparent",
            command=self.show_theme_menu
        )
        theme_btn.pack(side="left", padx=5)

        # 快捷键菜单按钮
        hotkey_btn = ctk.CTkButton(
            self.title_bar,
            text="快捷键",
            width=60,
            height=30,
            fg_color="transparent",
            command=self.show_hotkey_menu
        )
        hotkey_btn.pack(side="left", padx=5)

        # 主内容区域
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # 应用卡片容器
        self.app_canvas = ctk.CTkCanvas(self.main_frame, bg="#2b2b2b", highlightthickness=0)
        self.app_canvas.pack(side="left", fill="both", expand=True)

        self.scrollbar = ctk.CTkScrollbar(self.main_frame, command=self.app_canvas.yview)
        self.scrollbar.pack(side="right", fill="y")

        self.app_canvas.configure(yscrollcommand=self.scrollbar.set)
        self.app_canvas.bind('<Configure>', lambda e: self.app_canvas.configure(scrollregion=self.app_canvas.bbox("all")))

        self.app_frame = ctk.CTkFrame(self.app_canvas)
        self.app_canvas.create_window((0, 0), window=self.app_frame, anchor="nw")

        # 初始加载卡片
        self.update_app_cards()

    def show_file_menu(self):
        """显示文件菜单"""
        menu = ctk.CTkToplevel(self)
        menu.geometry("120x150")
        menu.overrideredirect(True)
        menu.attributes("-topmost", True)

        # 获取按钮位置
        x = self.title_bar.winfo_rootx() + 70
        y = self.title_bar.winfo_rooty() + 40
        menu.geometry(f"+{x}+{y}")

        ctk.CTkButton(
            menu,
            text="编辑配置",
            command=lambda: [self.open_config_editor(), menu.destroy()]
        ).pack(fill="x", padx=5, pady=5)

        ctk.CTkButton(
            menu,
            text="刷新",
            command=lambda: [self.refresh_apps(), menu.destroy()]
        ).pack(fill="x", padx=5, pady=5)

        ctk.CTkButton(
            menu,
            text="退出",
            command=self.quit_app
        ).pack(fill="x", padx=5, pady=5)

        # 点击外部关闭菜单
        menu.bind("<FocusOut>", lambda e: menu.destroy())

    def show_theme_menu(self):
        """显示主题菜单"""
        menu = ctk.CTkToplevel(self)
        menu.geometry("200x180")
        menu.overrideredirect(True)
        menu.attributes("-topmost", True)

        # 获取按钮位置
        x = self.title_bar.winfo_rootx() + 140
        y = self.title_bar.winfo_rooty() + 40
        menu.geometry(f"+{x}+{y}")

        # 主题模式选择
        ctk.CTkLabel(menu, text="主题模式").pack(pady=5)

        mode_var = ctk.StringVar(value=self.theme_settings['mode'])
        for mode in ['light', 'dark', 'system']:
            ctk.CTkRadioButton(
                menu,
                text=mode.capitalize(),
                variable=mode_var,
                value=mode,
                command=lambda m=mode: [  # 使用默认参数避免lambda捕获最后的mode值
                    self.theme_settings.update({'mode': m}),
                    ctk.set_appearance_mode(m),
                    menu.destroy(),
                    self.save_config()
                ]
            ).pack(anchor="w", padx=20)

        # 主题颜色选择
        ctk.CTkLabel(menu, text="主题颜色").pack(pady=5)

        color_var = ctk.StringVar(value=self.theme_settings['color_theme'])
        for color in ['blue', 'green', 'dark-blue']:
            ctk.CTkRadioButton(
                menu,
                text=color.capitalize(),
                variable=color_var,
                value=color,
                command=lambda c=color: [  # 使用默认参数避免lambda捕获最后的color值
                    self.theme_settings.update({'color_theme': c}),
                    ctk.set_default_color_theme(c),
                    menu.destroy(),
                    self.save_config()
                ]
            ).pack(anchor="w", padx=20)

        menu.bind("<FocusOut>", lambda e: menu.destroy())

    def show_hotkey_menu(self):
        """显示快捷键设置菜单"""
        menu = ctk.CTkToplevel(self)
        menu.geometry("300x200")
        menu.overrideredirect(True)
        menu.attributes("-topmost", True)

        # 获取按钮位置
        x = self.title_bar.winfo_rootx() + 210
        y = self.title_bar.winfo_rooty() + 40
        menu.geometry(f"+{x}+{y}")

        # 快捷键设置表单
        form_frame = ctk.CTkFrame(menu, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # 显示窗口快捷键
        ctk.CTkLabel(form_frame, text="显示窗口:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        show_entry = ctk.CTkEntry(form_frame)
        show_entry.insert(0, self.hotkey_settings['show_window'])
        show_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        # 切换主题快捷键
        ctk.CTkLabel(form_frame, text="切换主题:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        theme_entry = ctk.CTkEntry(form_frame)
        theme_entry.insert(0, self.hotkey_settings['toggle_theme'])
        theme_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        # 保存按钮
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)

        ctk.CTkButton(
            btn_frame,
            text="保存",
            command=lambda: [
                self.hotkey_settings.update({
                    'show_window': show_entry.get(),
                    'toggle_theme': theme_entry.get()
                }),
                self.setup_hotkeys(),
                self.save_config(),
                menu.destroy()
            ]
        ).pack(side="left", padx=5)

        menu.bind("<FocusOut>", lambda e: menu.destroy())

    def show_lang_menu(self):
        """显示语言菜单"""
        menu = ctk.CTkToplevel(self)
        menu.geometry("120x100")
        menu.overrideredirect(True)
        menu.attributes("-topmost", True)

        # 获取按钮位置
        x = self.title_bar.winfo_rootx() + 140
        y = self.title_bar.winfo_rooty() + 40
        menu.geometry(f"+{x}+{y}")

        ctk.CTkButton(
            menu,
            text="中文",
            command=lambda: [self.change_language('zh'), menu.destroy()]
        ).pack(fill="x", padx=5, pady=5)

        ctk.CTkButton(
            menu,
            text="English",
            command=lambda: [self.change_language('en'), menu.destroy()]
        ).pack(fill="x", padx=5, pady=5)

        # 点击外部关闭菜单
        menu.bind("<FocusOut>", lambda e: menu.destroy())

    def show_help_menu(self):
        """显示帮助菜单"""
        menu = ctk.CTkToplevel(self)
        menu.geometry("120x80")
        menu.overrideredirect(True)
        menu.attributes("-topmost", True)

        # 获取按钮位置
        x = self.title_bar.winfo_rootx() + 210
        y = self.title_bar.winfo_rooty() + 40
        menu.geometry(f"+{x}+{y}")

        ctk.CTkButton(
            menu,
            text="关于",
            command=lambda: [self.show_about(), menu.destroy()]
        ).pack(fill="x", padx=5, pady=5)

        # 点击外部关闭菜单
        menu.bind("<FocusOut>", lambda e: menu.destroy())

    def change_language(self, lang: str):
        """切换语言"""
        # 这里可以添加多语言支持的具体实现
        pass

    def refresh_apps(self):
        """刷新应用列表"""
        self.load_config()
        self.update_app_cards()

    def update_app_cards(self):
        """更新所有应用卡片"""
        # 清除现有卡片
        for widget in self.app_frame.winfo_children():
            widget.destroy()

        # 设置每行显示3个应用
        apps_per_row = 3
        row, col = 0, 0

        for app_name, app_data in self.apps.items():
            self.create_app_card(app_name, app_data, row, col)
            col += 1
            if col >= apps_per_row:
                col = 0
                row += 1

    def create_app_card(self, app_name: str, app_data: Dict, row: int, col: int):
        """创建卡片式应用按钮"""
        is_running = self.is_app_running(app_data.get('process'))

        card = ctk.CTkFrame(
            self.app_frame,
            border_width=1,
            border_color="#6c71c4" if is_running else "#3a3a3a",
            corner_radius=15,
            fg_color=("#2a2a2a" if is_running else "#1a1a1a"),
            width=280,
            height=180
        )
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")

        # 绑定点击事件
        card.bind("<Button-1>", lambda e, n=app_name, d=app_data: self.handle_card_click(n, d))

        # 内容容器
        content_frame = ctk.CTkFrame(card, fg_color="transparent")
        content_frame.pack(expand=True, fill="both", padx=10, pady=10)

        # 应用图标
        icon_path = app_data.get('icon', '')
        if icon_path and os.path.exists(icon_path):
            try:
                icon = ctk.CTkImage(
                    light_image=Image.open(icon_path),
                    size=(64, 64)
                )
                icon_label = ctk.CTkLabel(content_frame, image=icon, text="")
                icon_label.pack(pady=5)
            except:
                pass

        # 应用名称
        name_label = ctk.CTkLabel(
            content_frame,
            text=app_name,
            font=("Arial", 14, "bold"),
            anchor="center"
        )
        name_label.pack(pady=(5, 0))

        # 状态指示器
        status_label = ctk.CTkLabel(
            content_frame,
            text="运行中" if is_running else "未运行",
            text_color="#6c71c4" if is_running else "#859900",
            font=("Arial", 11)
        )
        status_label.pack(pady=(5, 0))

    def handle_card_click(self, app_name: str, app_data: Dict):
        """优化后的卡片点击处理"""
        process_name = app_data.get('process')
        exe_path = app_data.get('path')

        if self.is_app_running(process_name):
            self.prompt_terminate(app_name, process_name)
        else:
            # 使用线程池优化线程管理
            if not hasattr(self, '_thread_pool'):
                self._thread_pool = []

            # 清理已完成线程
            self._thread_pool = [t for t in self._thread_pool if t.is_alive()]

            # 启动新线程
            t = threading.Thread(
                target=self.launch_app_async,
                args=(app_name, exe_path),
                daemon=True
            )
            t.start()
            self._thread_pool.append(t)

    def launch_app_async(self, app_name: str, exe_path: str):
        """优化后的异步启动应用"""
        try:
            # 使用shell=True可以更快启动某些应用
            subprocess.Popen(exe_path, shell=True)

            # 使用after延迟刷新而不是sleep
            self.after(300, self.update_app_cards)
        except Exception as e:
            self.after(100, lambda: self.show_error(f"启动失败: {str(e)}"))

    def is_app_running(self, process_name: str) -> bool:
        """优化后的应用运行状态检测"""
        if not process_name:
            return False
        try:
            # 使用更高效的进程检测方式
            return process_name.lower() in (p.name().lower() for p in psutil.process_iter(['name']))
        except:
            return False

    def prompt_terminate(self, app_name: str, process_name: str):
        """提示终止应用"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("提示")
        dialog.geometry("400x200")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text=f"{app_name} 已经在运行，是否要终止它？",
            font=("Arial", 14)
        ).pack(pady=20)

        def terminate():
            for proc in psutil.process_iter(['name']):
                if proc.info['name'] == process_name:
                    proc.kill()
            self.update_app_cards()
            dialog.destroy()

        btn_frame = ctk.CTkFrame(dialog)
        btn_frame.pack(pady=10)

        ctk.CTkButton(
            btn_frame,
            text="终止",
            fg_color="#dc322f",
            command=terminate
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            btn_frame,
            text="取消",
            command=dialog.destroy
        ).pack(side="left", padx=10)

    def show_error(self, message: str):
        """显示错误消息"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("错误")
        dialog.geometry("400x150")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text=message,
            font=("Arial", 12)
        ).pack(pady=20)

        ctk.CTkButton(
            dialog,
            text="确定",
            command=dialog.destroy
        ).pack(pady=10)

if __name__ == "__main__":
    app = AppLauncher()
    app.mainloop()
