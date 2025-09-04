import customtkinter as ctk
import toml
import os
from typing import Dict
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog

class ConfigEditor(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("配置编辑器")
        self.geometry("900x650")
        self.parent = parent

        # 设置窗口图标
        self.set_window_icon()

        self.config_path = os.path.join(os.path.dirname(__file__), 'config.toml')
        self.load_config()

        self.create_widgets()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def set_window_icon(self):
        """设置窗口图标"""
        icon_path = os.path.join(os.path.dirname(__file__), 'icon.png')
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
                self.after(300, lambda: self.iconphoto(False, ImageTk.PhotoImage(file=icon_path)))
            except:
                pass

    def load_config(self):
        """加载配置"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = toml.load(f)
                self.apps: Dict[str, Dict] = self.config.get('apps', {})
                self.theme_settings = self.config.get('theme', {'mode': 'system', 'color_theme': 'blue'})
                self.hotkey_settings = self.config.get('hotkeys', {'show_window': 'ctrl+alt+a', 'toggle_theme': 'ctrl+alt+t'})
        except FileNotFoundError:
            self.config = {
                'apps': {},
                'tray_icon': 'default',
                'theme': {'mode': 'system', 'color_theme': 'blue'},
                'hotkeys': {'show_window': 'ctrl+alt+a', 'toggle_theme': 'ctrl+alt+t'}
            }
            self.apps = {}

    def save_config(self):
        """保存配置"""
        self.config['theme'] = self.theme_settings
        self.config['hotkeys'] = self.hotkey_settings
        with open(self.config_path, 'w', encoding='utf-8') as f:
            toml.dump(self.config, f)
        self.parent.refresh_apps()

    def on_close(self):
        """关闭窗口时保存配置"""
        self.save_config()
        self.destroy()

    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # 自定义标题栏
        title_bar = ctk.CTkFrame(main_frame, height=40, corner_radius=0)
        title_bar.pack(fill="x", padx=0, pady=0)

        ctk.CTkLabel(
            title_bar,
            text="配置编辑器",
            font=("Arial", 14, "bold")
        ).pack(side="left", padx=10)

        # 内容区域
        content_frame = ctk.CTkFrame(main_frame)
        content_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # 左侧应用列表
        app_list_frame = ctk.CTkFrame(content_frame, width=250)
        app_list_frame.pack(side="left", fill="y", padx=5, pady=5)

        # 应用列表标题
        ctk.CTkLabel(
            app_list_frame,
            text="应用列表",
            font=("Arial", 14, "bold")
        ).pack(pady=10)

        self.app_listbox = ctk.CTkScrollableFrame(app_list_frame)
        self.app_listbox.pack(fill="both", expand=True, padx=5, pady=5)

        # 添加应用按钮
        ctk.CTkButton(
            app_list_frame,
            text="添加应用",
            command=self.add_app
        ).pack(fill="x", padx=5, pady=5)

        # 右侧编辑区域
        self.editor_frame = ctk.CTkFrame(content_frame)
        self.editor_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)

        # 全局设置区域
        self.create_global_settings()

        # 初始化应用列表
        self.update_app_list()

    def create_global_settings(self):
        """创建全局设置区域"""
        settings_frame = ctk.CTkFrame(self.editor_frame)
        settings_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            settings_frame,
            text="全局设置",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 10))

        # 托盘图标设置
        icon_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        icon_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(icon_frame, text="托盘图标:").pack(side="left", padx=5)

        self.icon_entry = ctk.CTkEntry(icon_frame)
        self.icon_entry.insert(0, self.config.get('tray_icon', 'default'))
        self.icon_entry.pack(side="left", fill="x", expand=True, padx=5)

        ctk.CTkButton(
            icon_frame,
            text="浏览...",
            width=80,
            command=self.browse_icon
        ).pack(side="left", padx=5)

        # 主题设置
        theme_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        theme_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(theme_frame, text="主题模式:").pack(side="left", padx=5)

        self.theme_mode_var = ctk.StringVar(value=self.theme_settings['mode'])
        theme_mode_menu = ctk.CTkOptionMenu(
            theme_frame,
            values=["light", "dark", "system"],
            variable=self.theme_mode_var
        )
        theme_mode_menu.pack(side="left", padx=5)

        ctk.CTkLabel(theme_frame, text="主题颜色:").pack(side="left", padx=5)

        self.theme_color_var = ctk.StringVar(value=self.theme_settings['color_theme'])
        theme_color_menu = ctk.CTkOptionMenu(
            theme_frame,
            values=["blue", "green", "dark-blue"],
            variable=self.theme_color_var
        )
        theme_color_menu.pack(side="left", padx=5)

        # 快捷键设置
        hotkey_frame = ctk.CTkFrame(settings_frame, fg_color="transparent")
        hotkey_frame.pack(fill="x", pady=5)

        ctk.CTkLabel(hotkey_frame, text="显示窗口快捷键:").pack(side="left", padx=5)

        self.show_hotkey_entry = ctk.CTkEntry(hotkey_frame)
        self.show_hotkey_entry.insert(0, self.hotkey_settings['show_window'])
        self.show_hotkey_entry.pack(side="left", padx=5)

        ctk.CTkLabel(hotkey_frame, text="切换主题快捷键:").pack(side="left", padx=5)

        self.theme_hotkey_entry = ctk.CTkEntry(hotkey_frame)
        self.theme_hotkey_entry.insert(0, self.hotkey_settings['toggle_theme'])
        self.theme_hotkey_entry.pack(side="left", padx=5)

        # 保存按钮
        ctk.CTkButton(
            settings_frame,
            text="保存全局设置",
            command=self.save_global_settings
        ).pack(pady=10)

    def browse_icon(self):
        """浏览选择图标文件"""
        file_path = filedialog.askopenfilename(
            title="选择托盘图标",
            filetypes=[("Image Files", "*.png;*.jpg;*.ico")]
        )
        if file_path:
            self.icon_entry.delete(0, tk.END)
            self.icon_entry.insert(0, file_path)

    def save_global_settings(self):
        """保存全局设置"""
        self.config['tray_icon'] = self.icon_entry.get()
        self.theme_settings = {
            'mode': self.theme_mode_var.get(),
            'color_theme': self.theme_color_var.get()
        }
        self.hotkey_settings = {
            'show_window': self.show_hotkey_entry.get(),
            'toggle_theme': self.theme_hotkey_entry.get()
        }
        self.save_config()

    def update_app_list(self):
        """更新应用列表"""
        for widget in self.app_listbox.winfo_children():
            widget.destroy()

        for app_id in self.apps:
            btn = ctk.CTkButton(
                self.app_listbox,
                text=self.apps[app_id].get('name', app_id),
                command=lambda id=app_id: self.show_app_editor(id),
                anchor="w"
            )
            btn.pack(fill="x", pady=2)

    def show_app_editor(self, app_id: str):
        """显示应用编辑器"""
        for widget in self.editor_frame.winfo_children():
            widget.destroy()

        app_data = self.apps[app_id]

        # 标题
        ctk.CTkLabel(
            self.editor_frame,
            text="应用设置",
            font=("Arial", 14, "bold")
        ).pack(anchor="w", pady=(0, 10))

        # 表单框架
        form_frame = ctk.CTkFrame(self.editor_frame, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # 应用ID
        ctk.CTkLabel(form_frame, text="应用ID:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.id_entry = ctk.CTkEntry(form_frame)
        self.id_entry.insert(0, app_id)
        self.id_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        # 应用名称
        ctk.CTkLabel(form_frame, text="显示名称:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.name_entry = ctk.CTkEntry(form_frame)
        self.name_entry.insert(0, app_data.get('name', ''))
        self.name_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        # 应用路径
        ctk.CTkLabel(form_frame, text="可执行路径:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        path_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        path_frame.grid(row=2, column=1, sticky="ew", padx=5, pady=5)

        self.path_entry = ctk.CTkEntry(path_frame)
        self.path_entry.insert(0, app_data.get('path', ''))
        self.path_entry.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            path_frame,
            text="浏览...",
            width=80,
            command=lambda: self.browse_file(self.path_entry)
        ).pack(side="left", padx=5)

        # 进程名称
        ctk.CTkLabel(form_frame, text="进程名称:").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        self.process_entry = ctk.CTkEntry(form_frame)
        self.process_entry.insert(0, app_data.get('process', ''))
        self.process_entry.grid(row=3, column=1, sticky="ew", padx=5, pady=5)

        # 图标路径
        ctk.CTkLabel(form_frame, text="图标路径:").grid(row=4, column=0, sticky="e", padx=5, pady=5)
        icon_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        icon_frame.grid(row=4, column=1, sticky="ew", padx=5, pady=5)

        self.icon_entry = ctk.CTkEntry(icon_frame)
        self.icon_entry.insert(0, app_data.get('icon', ''))
        self.icon_entry.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            icon_frame,
            text="浏览...",
            width=80,
            command=lambda: self.browse_file(self.icon_entry)
        ).pack(side="left", padx=5)

        # 预览区域
        preview_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        preview_frame.grid(row=5, column=0, columnspan=2, pady=10)

        ctk.CTkLabel(preview_frame, text="图标预览:").pack(side="left", padx=5)
        self.icon_preview = ctk.CTkLabel(preview_frame, text="无图标")
        self.icon_preview.pack(side="left", padx=5)

        # 更新预览
        self.update_icon_preview()

        # 按钮区域
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.grid(row=6, column=0, columnspan=2, pady=10)

        ctk.CTkButton(
            btn_frame,
            text="保存",
            command=lambda: self.save_app(
                app_id,
                self.id_entry.get(),
                self.name_entry.get(),
                self.path_entry.get(),
                self.process_entry.get(),
                self.icon_entry.get()
            )
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="删除",
            fg_color="#dc322f",
            command=lambda: self.delete_app(app_id)
        ).pack(side="left", padx=5)

        # 绑定事件
        self.icon_entry.bind("<KeyRelease>", lambda e: self.update_icon_preview())

    def browse_file(self, entry_widget):
        """浏览选择文件"""
        file_path = filedialog.askopenfilename(title="选择文件")
        if file_path:
            entry_widget.delete(0, tk.END)
            entry_widget.insert(0, file_path)
            self.update_icon_preview()

    def update_icon_preview(self):
        """更新图标预览"""
        icon_path = self.icon_entry.get()
        if icon_path and os.path.exists(icon_path):
            try:
                image = Image.open(icon_path)
                image.thumbnail((32, 32))
                photo = ImageTk.PhotoImage(image)
                self.icon_preview.configure(image=photo, text="")
                self.icon_preview.image = photo  # 保持引用
            except:
                self.icon_preview.configure(image=None, text="无效图标")
        else:
            self.icon_preview.configure(image=None, text="无图标")

    def add_app(self):
        """添加新应用"""
        new_id = f"app_{len(self.apps) + 1}"
        self.apps[new_id] = {
            'name': f"新应用 {len(self.apps) + 1}",
            'path': '',
            'process': '',
            'icon': ''
        }
        self.update_app_list()
        self.show_app_editor(new_id)
        self.save_config()

    def save_app(self, old_id: str, new_id: str, name: str, path: str, process: str, icon: str):
        """保存应用配置"""
        if old_id != new_id:
            if new_id in self.apps:
                self.show_error("应用ID已存在")
                return
            self.apps[new_id] = self.apps.pop(old_id)

        self.apps[new_id].update({
            'name': name,
            'path': path,
            'process': process,
            'icon': icon
        })

        self.save_config()
        self.update_app_list()
        self.show_app_editor(new_id)

    def delete_app(self, app_id: str):
        """删除应用"""
        if app_id in self.apps:
            del self.apps[app_id]
            self.save_config()
            self.update_app_list()
            # 清空编辑器
            for widget in self.editor_frame.winfo_children():
                widget.destroy()

    def show_error(self, message: str):
        """显示错误消息"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("错误")
        dialog.geometry("300x150")
        dialog.transient(self)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text=message).pack(pady=20)
        ctk.CTkButton(dialog, text="确定", command=dialog.destroy).pack(pady=10)

if __name__ == "__main__":
    root = ctk.CTk()
    editor = ConfigEditor(root)
    root.mainloop()
