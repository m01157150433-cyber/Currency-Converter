import tkinter as tk
from tkinter import ttk, messagebox
import requests
from tkinter import font as tkfont
import os
import sys
import ctypes

def resource_path(relative_path):
    """获取资源绝对路径（兼容 PyInstaller 打包）"""
    if getattr(sys, "frozen", False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def play_mp3(file_path):
    """用 Windows MCI 播放 MP3，不依赖 pygame/numpy"""
    winmm = ctypes.windll.winmm
    alias = "currency_success"
    winmm.mciSendStringW(f"close {alias}", None, 0, None)
    safe_path = os.path.normpath(file_path)
    err = winmm.mciSendStringW(
        f'open "{safe_path}" type mpegvideo alias {alias}', None, 0, None
    )
    if err:
        raise RuntimeError(f"MCI open failed: {err}")
    winmm.mciSendStringW(f"play {alias} from 0", None, 0, None)

API_KEY = "dee3ab1d53a9e82b6ca6f5cf"  # 请替换为你的 API Key
API_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/"

# 亚洲常用货币代码
ASIA_CURRENCIES = [
    "CNY", "JPY", "KRW", "TWD", "HKD", "SGD", "INR", "IDR", "THB", 
    "MYR", "VND", "PKR", "BDT", "PHP", "AED", "USD", "EUR", "GBP"
]

# 多语言支持
LANGUAGES = {
    "zh": {
        "title": "💱 实时货币转换器",
        "amount": "金额:",
        "from": "从货币:",
        "to": "转换到:",
        "convert": "立即转换",
        "error_fetch": "获取汇率失败: ",
        "error_convert": "无法转换货币: ",
        "language": "🇬🇧 切换英文",
        "error_amount": "请输入有效金额",
        "result_default": "输入金额查看转换结果"
    },
    "en": {
        "title": "💱 Currency Converter",
        "amount": "Amount:",
        "from": "From:",
        "to": "To:",
        "convert": "Convert Now",
        "error_fetch": "Failed to fetch rates: ",
        "error_convert": "Conversion failed: ",
        "language": "🇨🇳 Switch to Chinese",
        "error_amount": "Please enter valid amount",
        "result_default": "Enter amount to see conversion"
    }
}

class CurrencyConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Currency Converter Pro")
        self.root.geometry("520x480")
        self.root.configure(bg="#f5f7fa")
        self.root.resizable(False, False)
        
        # 当前语言设置
        self.language = "zh"
        
        # 颜色方案
        self.primary_color = "#4361ee"
        self.secondary_color = "#3a0ca3"
        self.accent_color = "#f72585"
        self.bg_color = "#f5f7fa"
        self.card_color = "#ffffff"
        self.text_color = "#2b2d42"
        self.highlight_color = "#4cc9f0"
        self.entry_bg = "#f8f9fa"
        
        # 字体设置
        self.title_font = ("Helvetica", 20, "bold")
        self.label_font = ("Helvetica", 12)
        self.button_font = ("Helvetica", 12, "bold")
        self.result_font = ("Helvetica", 14, "bold")
        
        # 加载音效
        self.load_sounds()
        
        # 主卡片容器
        self.card = tk.Frame(root, bg=self.card_color, padx=25, pady=25, 
                            relief=tk.RAISED, bd=2, highlightbackground="#e0e0e0")
        self.card.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        # 标题区域
        self.title_frame = tk.Frame(self.card, bg=self.card_color)
        self.title_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.title_label = tk.Label(
            self.title_frame, 
            font=self.title_font, 
            bg=self.card_color, 
            fg=self.primary_color
        )
        self.title_label.pack(side=tk.LEFT)
        
        # 语言切换按钮
        self.lang_btn = tk.Button(
            self.title_frame, 
            command=self.switch_language, 
            font=("Helvetica", 10), 
            bg=self.card_color, 
            fg=self.secondary_color,
            bd=0,
            activebackground=self.card_color,
            activeforeground=self.accent_color
        )
        self.lang_btn.pack(side=tk.RIGHT)
        
        # 输入表单
        self.form_frame = tk.Frame(self.card, bg=self.card_color)
        self.form_frame.pack(fill=tk.X, pady=10)
        
        # ===== 金额输入 =====
        self.amount_var = tk.StringVar()
        self.amount_var.trace_add("write", self.validate_amount)
        
        self.amount_label = tk.Label(
            self.form_frame, 
            bg=self.card_color, 
            font=self.label_font,
            fg=self.text_color
        )
        self.amount_label.grid(row=0, column=0, padx=5, pady=8, sticky="e")
        
        self.amount_entry = tk.Entry(
            self.form_frame, 
            textvariable=self.amount_var, 
            font=self.label_font, 
            width=20,
            bd=2,
            relief=tk.GROOVE,
            highlightthickness=0,
            bg=self.entry_bg,
            insertbackground=self.primary_color
        )
        self.amount_entry.grid(row=0, column=1, padx=5, pady=8)
        self.amount_entry.bind("<FocusIn>", lambda e: self.highlight_entry(self.amount_entry))
        self.amount_entry.bind("<FocusOut>", lambda e: self.unhighlight_entry(self.amount_entry))
        self.amount_entry.focus()
        
        # ===== 从货币选择 =====
        self.from_currency = tk.StringVar()
        
        self.from_label = tk.Label(
            self.form_frame, 
            bg=self.card_color, 
            font=self.label_font,
            fg=self.text_color
        )
        self.from_label.grid(row=1, column=0, padx=5, pady=8, sticky="e")
        
        self.from_combo = ttk.Combobox(
            self.form_frame, 
            textvariable=self.from_currency, 
            font=self.label_font, 
            width=18,
            state="readonly"
        )
        self.from_combo.grid(row=1, column=1, padx=5, pady=8)
        self.from_combo.bind("<<ComboboxSelected>>", self.on_currency_select)
        
        # 货币标志标签
        self.from_flag = tk.Label(self.form_frame, text="", font=("Arial", 16), bg=self.card_color)
        self.from_flag.grid(row=1, column=2, padx=(5, 0))
        
        # ===== 到货币选择 =====
        self.to_currency = tk.StringVar()
        
        self.to_label = tk.Label(
            self.form_frame, 
            bg=self.card_color, 
            font=self.label_font,
            fg=self.text_color
        )
        self.to_label.grid(row=2, column=0, padx=5, pady=8, sticky="e")
        
        self.to_combo = ttk.Combobox(
            self.form_frame, 
            textvariable=self.to_currency, 
            font=self.label_font, 
            width=18,
            state="readonly"
        )
        self.to_combo.grid(row=2, column=1, padx=5, pady=8)
        self.to_combo.bind("<<ComboboxSelected>>", self.on_currency_select)
        
        # 货币标志标签
        self.to_flag = tk.Label(self.form_frame, text="", font=("Arial", 16), bg=self.card_color)
        self.to_flag.grid(row=2, column=2, padx=(5, 0))
        
        # 交换货币按钮
        self.swap_btn = tk.Button(
            self.form_frame,
            text="⇄",
            command=self.swap_currencies,
            font=("Arial", 10, "bold"),
            bg=self.card_color,
            fg=self.primary_color,
            bd=1,
            relief=tk.RAISED,
            width=2
        )
        self.swap_btn.grid(row=1, column=3, rowspan=2, padx=(10, 0), pady=5)
        
        # 转换按钮
        self.convert_btn = tk.Button(
            self.card, 
            command=self.convert, 
            font=self.button_font, 
            bg=self.primary_color, 
            fg="white",
            bd=0,
            padx=25,
            pady=10,
            activebackground=self.secondary_color
        )
        self.convert_btn.pack(pady=(15, 10))
        
        # 结果展示
        self.result_var = tk.StringVar()
        self.result_label = tk.Label(
            self.card, 
            textvariable=self.result_var, 
            font=self.result_font, 
            fg=self.primary_color, 
            bg=self.card_color,
            pady=15,
            wraplength=350
        )
        self.result_label.pack()
        
        # 初始化语言和货币
        self.set_language()
        self.load_currencies()
        
        # 设置默认结果
        self.result_var.set(LANGUAGES[self.language]["result_default"])

    def load_sounds(self):
        """加载MP3音效"""
        self.sound_file = resource_path("success.mp3")
        self.has_sound = os.path.exists(self.sound_file)

    def play_success_sound(self):
        """播放成功音效(MP3格式)"""
        if not self.has_sound:
            return
        try:
            play_mp3(self.sound_file)
        except Exception as e:
            print(f"播放音效失败: {e}")

    def validate_amount(self, *args):
        """实时验证金额输入"""
        value = self.amount_var.get()
        if value and not value.replace('.', '', 1).isdigit():
            self.amount_var.set(value[:-1])

    def highlight_entry(self, entry):
        """高亮输入框"""
        entry.config(highlightbackground=self.primary_color, highlightcolor=self.primary_color, highlightthickness=1)

    def unhighlight_entry(self, entry):
        """取消高亮输入框"""
        entry.config(highlightthickness=0)

    def on_currency_select(self, event):
        """货币选择时更新标志"""
        self.update_currency_flags()
        
    def update_currency_flags(self):
        """更新货币标志"""
        # 简化的货币标志映射
        flag_map = {
            "CNY": "🇨🇳", "JPY": "🇯🇵", "KRW": "🇰🇷", "TWD": "🇹🇼", 
            "HKD": "🇭🇰", "SGD": "🇸🇬", "INR": "🇮🇳", "IDR": "🇮🇩", 
            "THB": "🇹🇭", "MYR": "🇲🇾", "VND": "🇻🇳", "PKR": "🇵🇰", 
            "BDT": "🇧🇩", "PHP": "🇵🇭", "AED": "🇦🇪", "USD": "🇺🇸", 
            "EUR": "🇪🇺", "GBP": "🇬🇧"
        }
        
        from_cur = self.from_currency.get()
        to_cur = self.to_currency.get()
        
        self.from_flag.config(text=flag_map.get(from_cur, ""))
        self.to_flag.config(text=flag_map.get(to_cur, ""))

    def swap_currencies(self):
        """交换货币"""
        from_cur = self.from_currency.get()
        to_cur = self.to_currency.get()
        
        if from_cur and to_cur:
            self.from_currency.set(to_cur)
            self.to_currency.set(from_cur)
            self.update_currency_flags()

    def set_language(self):
        """设置界面语言"""
        lang = LANGUAGES[self.language]
        self.title_label.config(text=lang["title"])
        self.amount_label.config(text=lang["amount"])
        self.from_label.config(text=lang["from"])
        self.to_label.config(text=lang["to"])
        self.convert_btn.config(text=lang["convert"])
        self.lang_btn.config(text=lang["language"])

    def switch_language(self):
        """切换语言"""
        self.language = "en" if self.language == "zh" else "zh"
        self.set_language()
        if self.result_var.get() == LANGUAGES["zh" if self.language == "en" else "en"]["result_default"]:
            self.result_var.set(LANGUAGES[self.language]["result_default"])

    def load_currencies(self):
        """加载货币列表"""
        try:
            self.from_combo['values'] = sorted(ASIA_CURRENCIES)
            self.to_combo['values'] = sorted(ASIA_CURRENCIES)
            self.from_combo.set("USD")
            self.to_combo.set("CNY")
            self.update_currency_flags()
        except Exception as e:
            msg = LANGUAGES[self.language]["error_fetch"] + str(e)
            messagebox.showerror("Error", msg)

    def convert(self):
        """执行货币转换"""
        from_cur = self.from_currency.get()
        to_cur = self.to_currency.get()
        amount = self.amount_var.get()

        if not amount:
            messagebox.showwarning("Warning", LANGUAGES[self.language]["error_amount"])
            return
            
        try:
            amount = float(amount)
            response = requests.get(API_URL + from_cur)
            data = response.json()
            
            if data.get('result') == 'error':
                raise Exception(data.get('error-type', 'Unknown error'))
                
            rate = data['conversion_rates'].get(to_cur)
            
            if rate is None:
                raise ValueError(f"No conversion rate for {to_cur}")
                
            converted = amount * rate
            result_text = f"{amount:,.2f} {from_cur} = {converted:,.2f} {to_cur}"
            self.result_var.set(result_text)
            
            # 视觉反馈
            self.result_label.config(fg=self.secondary_color)
            self.card.config(highlightbackground=self.highlight_color)
            self.play_success_sound()  # 播放成功音效
            
            # 动画效果
            self.flash_result_label()
            
        except ValueError:
            messagebox.showerror("Error", LANGUAGES[self.language]["error_amount"])
        except Exception as e:
            msg = LANGUAGES[self.language]["error_convert"] + str(e)
            messagebox.showerror("Error", msg)
            self.result_label.config(fg=self.accent_color)

    def flash_result_label(self):
        """结果标签闪烁动画"""
        for i in range(3):
            self.root.after(100 * i, lambda: self.result_label.config(fg=self.highlight_color))
            self.root.after(100 * i + 50, lambda: self.result_label.config(fg=self.secondary_color))
        
        self.root.after(350, lambda: self.card.config(highlightbackground="#e0e0e0"))

if __name__ == "__main__":
    root = tk.Tk()
    
    # 设置窗口图标
    try:
        root.iconbitmap("currency.ico")
    except:
        pass
        
    # 窗口居中
    window_width = 520
    window_height = 480
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width // 2) - (window_width // 2)
    y = (screen_height // 2) - (window_height // 2)
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    app = CurrencyConverterApp(root)
    root.mainloop()