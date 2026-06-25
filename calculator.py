import tkinter as tk
from tkinter import ttk
import math
import re
from datetime import datetime

class HoverButton(tk.Button):
    """Custom flat button with smooth color transition on hover and support for active selection."""
    def __init__(self, master, normal_bg, hover_bg, active_bg, normal_fg, hover_fg, active_fg, is_selected=False, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.normal_bg = normal_bg
        self.hover_bg = hover_bg
        self.active_bg = active_bg
        self.normal_fg = normal_fg
        self.hover_fg = hover_fg
        self.active_fg = active_fg
        self.is_selected = is_selected
        
        current_bg = self.active_bg if self.is_selected else self.normal_bg
        current_fg = self.active_fg if self.is_selected else self.normal_fg
        
        self.configure(
            bg=current_bg,
            fg=current_fg,
            activebackground=self.active_bg,
            activeforeground=self.active_fg,
            relief="flat",
            bd=0,
            highlightthickness=0,
            cursor="hand2"
        )
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.fade_job = None
        
    def set_selected(self, selected):
        """Set the button state as selected/active, locking its color."""
        self.is_selected = selected
        current_bg = self.active_bg if self.is_selected else self.normal_bg
        current_fg = self.active_fg if self.is_selected else self.normal_fg
        self.configure(bg=current_bg, fg=current_fg)
        
    def on_enter(self, event):
        if not self.is_selected:
            self.configure(fg=self.hover_fg)
            self.animate_bg(self.hover_bg)
        
    def on_leave(self, event):
        if not self.is_selected:
            self.configure(fg=self.normal_fg)
            self.animate_bg(self.normal_bg)

    def animate_bg(self, target_color):
        if self.fade_job:
            self.after_cancel(self.fade_job)
            self.fade_job = None
        self.fade_step(self.cget("bg"), target_color, 0, 6)

    def fade_step(self, current_hex, target_hex, step, total_steps):
        if self.is_selected:
            return
        if step > total_steps:
            self.configure(bg=target_hex)
            return
        
        try:
            r1, g1, b1 = self.master.winfo_rgb(current_hex)
            r2, g2, b2 = self.master.winfo_rgb(target_hex)
            
            # Map 16-bit to 8-bit color space
            r1, g1, b1 = r1 // 256, g1 // 256, b1 // 256
            r2, g2, b2 = r2 // 256, g2 // 256, b2 // 256
            
            r = int(r1 + (r2 - r1) * (step / total_steps))
            g = int(g1 + (g2 - g1) * (step / total_steps))
            b = int(b1 + (b2 - b1) * (step / total_steps))
            
            next_color = f"#{r:02x}{g:02x}{b:02x}"
            self.configure(bg=next_color)
            
            self.fade_job = self.after(15, lambda: self.fade_step(next_color, target_hex, step + 1, total_steps))
        except Exception:
            self.configure(bg=target_hex)

    def update_colors(self, normal_bg, hover_bg, active_bg, normal_fg, hover_fg, active_fg):
        self.normal_bg = normal_bg
        self.hover_bg = hover_bg
        self.active_bg = active_bg
        self.normal_fg = normal_fg
        self.hover_fg = hover_fg
        self.active_fg = active_fg
        current_bg = self.active_bg if self.is_selected else self.normal_bg
        current_fg = self.active_fg if self.is_selected else self.normal_fg
        self.configure(
            bg=current_bg,
            fg=current_fg,
            activebackground=self.active_bg,
            activeforeground=self.active_fg
        )


class SmartMultiCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Multi-Purpose Calculator")
        self.root.geometry("1024x640")
        self.root.resizable(False, False)
        
        # Center the window
        self.center_window()
        
        # Application state
        self.current_theme = "dark"
        self.active_module = "Scientific Calculator"
        self.expression = ""
        self.font_scale = 1.0  # Adjustable font scale factor
        self.history_log = []  # In-memory history list
        
        self.load_themes()
        self.setup_ui_layout()
        self.configure_combo_styles()
        self.rebuild_center()

    def center_window(self):
        self.root.update_idletasks()
        width = 1024
        height = 640
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def load_themes(self):
        self.themes = {
            "dark": {
                "bg": "#0B0F19",
                "sidebar_bg": "#0F172A",
                "display_bg": "#151C2C",
                "display_fg": "#FFFFFF",
                "btn_num_bg": "#1E293B",
                "btn_num_fg": "#FFFFFF",
                "btn_num_hover": "#334155",
                "btn_num_active": "#475569",
                "btn_op_bg": "#0EA5E9",
                "btn_op_fg": "#FFFFFF",
                "btn_op_hover": "#38BDF8",
                "btn_op_active": "#0284C7",
                "btn_spec_bg": "#475569",
                "btn_spec_fg": "#FFFFFF",
                "btn_spec_hover": "#64748B",
                "btn_spec_active": "#334155",
                "btn_eq_bg": "#10B981",
                "btn_eq_fg": "#FFFFFF",
                "btn_eq_hover": "#34D399",
                "btn_eq_active": "#059669",
            },
            "light": {
                "bg": "#F1F5F9",
                "sidebar_bg": "#E2E8F0",
                "display_bg": "#FFFFFF",
                "display_fg": "#0F172A",
                "btn_num_bg": "#E2E8F0",
                "btn_num_fg": "#0F172A",
                "btn_num_hover": "#CBD5E1",
                "btn_num_active": "#94A3B8",
                "btn_op_bg": "#3B82F6",
                "btn_op_fg": "#FFFFFF",
                "btn_op_hover": "#60A5FA",
                "btn_op_active": "#2563EB",
                "btn_spec_bg": "#CBD5E1",
                "btn_spec_fg": "#0F172A",
                "btn_spec_hover": "#94A3B8",
                "btn_spec_active": "#64748B",
                "btn_eq_bg": "#10B981",
                "btn_eq_fg": "#FFFFFF",
                "btn_eq_hover": "#34D399",
                "btn_eq_active": "#059669",
            }
        }

    def setup_ui_layout(self):
        theme = self.themes[self.current_theme]
        
        # Left Sidebar Frame
        self.left_sidebar = tk.Frame(self.root, bg=theme["sidebar_bg"], width=210)
        self.left_sidebar.pack(side="left", fill="y")
        self.left_sidebar.pack_propagate(False)
        
        # Right Sidebar Frame
        self.right_sidebar = tk.Frame(self.root, bg=theme["sidebar_bg"], width=210)
        self.right_sidebar.pack(side="right", fill="y")
        self.right_sidebar.pack_propagate(False)
        
        # Center Module Container
        self.center_pane = tk.Frame(self.root, bg=theme["bg"])
        self.center_pane.pack(side="left", fill="both", expand=True)
        
        # Header labels
        tk.Label(self.left_sidebar, text="Menu Utilities", font=("Segoe UI", 11, "bold"), bg=theme["sidebar_bg"], fg=theme["btn_op_bg"]).pack(pady=(15, 10))
        tk.Label(self.right_sidebar, text="Calculators & Config", font=("Segoe UI", 11, "bold"), bg=theme["sidebar_bg"], fg=theme["btn_op_bg"]).pack(pady=(15, 10))
        
        self.sidebar_buttons = {}
        
        # Left Sidebar buttons (6 items)
        left_btns = [
            "Basic Calculator",
            "Scientific Calculator",
            "Finance",
            "Statistical",
            "Retirement Planning",
            "Age Calculator"
        ]
        
        # Right Sidebar buttons (6 items)
        right_btns = [
            "Unit Converter",
            "Health Calculator",
            "History",
            "Settings",
            "Target Audience",
            "Toggle Theme"
        ]
        
        sidebar_color_theme = {
            "normal_bg": "#0D7ED6",
            "hover_bg": "#1E90FF",
            "active_bg": "#0A5C9E",
            "normal_fg": "#FFFFFF",
            "hover_fg": "#FFFFFF",
            "active_fg": "#FFFFFF"
        }
        
        for name in left_btns:
            btn = HoverButton(
                self.left_sidebar,
                text=name,
                font=("Segoe UI", 10, "bold"),
                normal_bg=sidebar_color_theme["normal_bg"],
                hover_bg=sidebar_color_theme["hover_bg"],
                active_bg=sidebar_color_theme["active_bg"],
                normal_fg=sidebar_color_theme["normal_fg"],
                hover_fg=sidebar_color_theme["hover_fg"],
                active_fg=sidebar_color_theme["active_fg"],
                command=lambda val=name: self.navigation_click(val)
            )
            btn.pack(fill="x", padx=15, pady=6, ipady=4)
            self.sidebar_buttons[name] = btn
            
        for name in right_btns:
            btn = HoverButton(
                self.right_sidebar,
                text=name,
                font=("Segoe UI", 10, "bold"),
                normal_bg=sidebar_color_theme["normal_bg"],
                hover_bg=sidebar_color_theme["hover_bg"],
                active_bg=sidebar_color_theme["active_bg"],
                normal_fg=sidebar_color_theme["normal_fg"],
                hover_fg=sidebar_color_theme["hover_fg"],
                active_fg=sidebar_color_theme["active_fg"],
                command=lambda val=name: self.navigation_click(val)
            )
            btn.pack(fill="x", padx=15, pady=6, ipady=4)
            self.sidebar_buttons[name] = btn

    def configure_combo_styles(self):
        theme = self.themes[self.current_theme]
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.style.configure(
            "TCombobox",
            fieldbackground=theme["display_bg"],
            background=theme["btn_num_bg"],
            foreground=theme["display_fg"],
            arrowcolor=theme["display_fg"],
            bordercolor=theme["bg"],
            lightcolor=theme["bg"],
            darkcolor=theme["bg"]
        )
        
        self.root.option_add("*TCombobox*Listbox.background", theme["display_bg"])
        self.root.option_add("*TCombobox*Listbox.foreground", theme["display_fg"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", theme["btn_op_bg"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", theme["btn_op_fg"])

    def navigation_click(self, target):
        if target == "Toggle Theme":
            self.toggle_theme()
            return
        
        self.active_module = target
        self.rebuild_center()

    def update_sidebar_highlights(self):
        for name, btn in self.sidebar_buttons.items():
            btn.set_selected(name == self.active_module)

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        theme = self.themes[self.current_theme]
        
        self.left_sidebar.configure(bg=theme["sidebar_bg"])
        self.right_sidebar.configure(bg=theme["sidebar_bg"])
        
        for widget in self.left_sidebar.winfo_children() + self.right_sidebar.winfo_children():
            if isinstance(widget, tk.Label):
                widget.configure(bg=theme["sidebar_bg"], fg=theme["btn_op_bg"])
                
        self.configure_combo_styles()
        self.rebuild_center()

    def get_category_colors(self, category, theme):
        if category == "num":
            return {
                "normal_bg": theme["btn_num_bg"],
                "hover_bg": theme["btn_num_hover"],
                "active_bg": theme["btn_num_active"],
                "normal_fg": theme["btn_num_fg"],
                "hover_fg": theme["btn_num_fg"],
                "active_fg": theme["btn_num_fg"]
            }
        elif category == "op":
            return {
                "normal_bg": theme["btn_op_bg"],
                "hover_bg": theme["btn_op_hover"],
                "active_bg": theme["btn_op_active"],
                "normal_fg": theme["btn_op_fg"],
                "hover_fg": theme["btn_op_fg"],
                "active_fg": theme["btn_op_fg"]
            }
        elif category == "eq":
            return {
                "normal_bg": theme["btn_eq_bg"],
                "hover_bg": theme["btn_eq_hover"],
                "active_bg": theme["btn_eq_active"],
                "normal_fg": theme["btn_eq_fg"],
                "hover_fg": theme["btn_eq_fg"],
                "active_fg": theme["btn_eq_fg"]
            }
        else:  # spec
            return {
                "normal_bg": theme["btn_spec_bg"],
                "hover_bg": theme["btn_spec_hover"],
                "active_bg": theme["btn_spec_active"],
                "normal_fg": theme["btn_spec_fg"],
                "hover_fg": theme["btn_spec_fg"],
                "active_fg": theme["btn_spec_fg"]
            }

    def scale_font(self, font_name, size, weight="normal"):
        """Utility to calculate dynamically scaled font parameters."""
        return (font_name, int(size * self.font_scale), weight)

    def add_history(self, expression, result):
        """Append a calculation step to the history logs."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.history_log.append({
            "time": timestamp,
            "expr": expression,
            "res": result
        })

    def rebuild_center(self):
        for widget in self.center_pane.winfo_children():
            widget.destroy()
            
        theme = self.themes[self.current_theme]
        self.center_pane.configure(bg=theme["bg"])
        
        # Branch builders
        if self.active_module == "Basic Calculator":
            self.build_basic_calc()
        elif self.active_module == "Scientific Calculator":
            self.build_scientific_calc()
        elif self.active_module == "Finance":
            self.build_finance()
        elif self.active_module == "Statistical":
            self.build_statistical()
        elif self.active_module == "Retirement Planning":
            self.build_retirement()
        elif self.active_module == "Age Calculator":
            self.build_age_calc()
        elif self.active_module == "Unit Converter":
            self.build_unit_conv()
        elif self.active_module == "Health Calculator":
            self.build_health()
        elif self.active_module == "History":
            self.build_history()
        elif self.active_module == "Settings":
            self.build_settings()
        elif self.active_module == "Target Audience":
            self.build_target_audience()
            
        self.update_sidebar_highlights()

    # --- Module: Basic Calculator ---
    def build_basic_calc(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Basic Calculator", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=(15, 5))
        
        disp_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], height=80, bd=0, relief="flat")
        disp_frame.pack(fill="x", padx=40, pady=10)
        disp_frame.pack_propagate(False)
        
        self.basic_display = tk.Entry(
            disp_frame,
            font=self.scale_font("Segoe UI", 24, "bold"),
            bg=theme["display_bg"],
            fg=theme["display_fg"],
            bd=0,
            justify="right",
            insertbackground=theme["display_fg"],
            state="readonly"
        )
        self.basic_display.pack(fill="both", expand=True, padx=15, pady=15)
        
        self.expression = ""
        self.update_basic_display("0")
        
        keypad_frame = tk.Frame(self.center_pane, bg=theme["bg"])
        keypad_frame.pack(fill="both", expand=True, padx=40, pady=(5, 20))
        
        buttons_def = [
            ("C", 0, 0, "spec"), ("⌫", 0, 1, "spec"), ("^", 0, 2, "spec"), ("÷", 0, 3, "op"),
            ("7", 1, 0, "num"),  ("8", 1, 1, "num"),  ("9", 1, 2, "num"),  ("×", 1, 3, "op"),
            ("4", 2, 0, "num"),  ("5", 2, 1, "num"),  ("6", 2, 2, "num"),  ("-", 2, 3, "op"),
            ("1", 3, 0, "num"),  ("2", 3, 1, "num"),  ("3", 3, 2, "num"),  ("+", 3, 3, "op"),
            ("√", 4, 0, "spec"), ("0", 4, 1, "num"),  (".", 4, 2, "num"),  ("%", 4, 3, "spec"),
            ("(", 5, 0, "spec"), (")", 5, 1, "spec"), ("=", 5, 2, "eq")
        ]
        
        for i in range(4):
            keypad_frame.columnconfigure(i, weight=1)
        for i in range(6):
            keypad_frame.rowconfigure(i, weight=1)
            
        for text, row, col, category in buttons_def:
            colors = self.get_category_colors(category, theme)
            
            if text == "C":
                cmd = self.clear_basic
            elif text == "⌫":
                cmd = self.backspace_basic
            elif text == "=":
                cmd = self.calculate_basic
            else:
                cmd = lambda val=text: self.basic_click(val)
                
            btn = HoverButton(
                keypad_frame,
                text=text,
                font=self.scale_font("Segoe UI", 12, "bold"),
                normal_bg=colors["normal_bg"],
                hover_bg=colors["hover_bg"],
                active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"],
                hover_fg=colors["hover_fg"],
                active_fg=colors["active_fg"],
                command=cmd
            )
            
            if text == "=":
                btn.grid(row=row, column=col, columnspan=2, sticky="nsew", padx=3, pady=3)
            else:
                btn.grid(row=row, column=col, sticky="nsew", padx=3, pady=3)

    def basic_click(self, value):
        if self.expression == "Error":
            self.expression = ""
        self.expression += str(value)
        self.update_basic_display(self.expression)

    def clear_basic(self):
        self.expression = ""
        self.update_basic_display("0")

    def backspace_basic(self):
        if self.expression == "Error":
            self.expression = ""
        elif len(self.expression) > 0:
            self.expression = self.expression[:-1]
        self.update_basic_display(self.expression if self.expression else "0")

    def calculate_basic(self):
        if not self.expression or self.expression == "Error":
            return
        orig_expr = self.expression
        try:
            expr = self.expression
            expr = expr.replace("√(", "sqrt(")
            expr = re.sub(r'√([0-9.]+)', r'sqrt(\1)', expr)
            expr = expr.replace("×", "*")
            expr = expr.replace("÷", "/")
            expr = expr.replace("^", "**")
            expr = expr.replace("%", "/100")
            
            check_str = expr.replace("sqrt", "")
            allowed = set("0123456789+-*/.() ")
            for char in check_str:
                if char not in allowed:
                    raise ValueError("Security issue")
                    
            result = eval(expr, {"__builtins__": {}}, {"sqrt": math.sqrt})
            
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)
            self.expression = str(result)
            self.update_basic_display(self.expression)
            self.add_history(orig_expr, self.expression)
        except Exception:
            self.expression = "Error"
            self.update_basic_display(self.expression)

    def update_basic_display(self, text):
        self.basic_display.configure(state="normal")
        self.basic_display.delete(0, tk.END)
        self.basic_display.insert(0, text)
        self.basic_display.configure(state="readonly")

    # --- Module: Scientific Calculator ---
    def build_scientific_calc(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Scientific Calculator", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=(15, 5))
        
        disp_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], height=80, bd=1, relief="solid", highlightthickness=0)
        disp_frame.pack(fill="x", padx=55, pady=10)
        disp_frame.pack_propagate(False)
        
        self.display_var = tk.StringVar(value="30")
        self.scientific_display = tk.Entry(
            disp_frame,
            textvariable=self.display_var,
            font=self.scale_font("Segoe UI", 24, "bold"),
            bg=theme["display_bg"],
            fg=theme["display_fg"],
            bd=0,
            justify="left"
        )
        self.scientific_display.pack(fill="both", expand=True, padx=15, pady=(10, 2))
        
        self.preview_var = tk.StringVar(value="sin(30)")
        preview_lbl = tk.Label(
            self.center_pane,
            textvariable=self.preview_var,
            font=self.scale_font("Segoe UI", 12),
            bg=theme["bg"],
            fg=theme["display_fg"] if self.current_theme == "light" else "#94A3B8"
        )
        preview_lbl.pack(pady=(2, 10))
        
        key_frame = tk.Frame(self.center_pane, bg=theme["bg"])
        key_frame.pack(fill="both", expand=True, padx=55, pady=(5, 30))
        
        for i in range(3):
            key_frame.columnconfigure(i, weight=1)
        for i in range(4):
            key_frame.rowconfigure(i, weight=1)
            
        sci_buttons = [
            ("sin", 0, 0), ("cos", 0, 1), ("tan", 0, 2),
            ("log", 1, 0), ("ln", 1, 1),  ("√", 1, 2),
            ("x²", 2, 0),  ("x³", 2, 1),  ("n!", 2, 2),
            ("π", 3, 0),   ("e", 3, 1),   ("=", 3, 2)
        ]
        
        teal_theme = {
            "normal_bg": "#14B8A6",
            "hover_bg": "#2DD4BF",
            "active_bg": "#0F766E",
            "normal_fg": "#FFFFFF",
            "hover_fg": "#FFFFFF",
            "active_fg": "#FFFFFF"
        }
        
        eq_colors = self.get_category_colors("eq", theme)
        
        for text, row, col in sci_buttons:
            colors = eq_colors if text == "=" else teal_theme
            
            btn = HoverButton(
                key_frame,
                text=text,
                font=self.scale_font("Segoe UI", 12, "bold"),
                normal_bg=colors["normal_bg"],
                hover_bg=colors["hover_bg"],
                active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"],
                hover_fg=colors["hover_fg"],
                active_fg=colors["active_fg"],
                command=lambda val=text: self.scientific_click(val)
            )
            btn.grid(row=row, column=col, sticky="nsew", padx=6, pady=6)

    def scientific_click(self, op):
        current = self.display_var.get().strip()
        
        if op == "=":
            self.calculate_scientific()
            return
            
        if self.display_var.get() == "Error":
            current = ""
            
        if op == "π":
            self.display_var.set(current + str(round(math.pi, 8)))
            return
        elif op == "e":
            self.display_var.set(current + str(round(math.e, 8)))
            return
            
        if op in ["sin", "cos", "tan", "log", "ln", "√"]:
            if current == "" or current == "0":
                self.display_var.set(f"{op}(")
            else:
                self.display_var.set(f"{op}({current})")
                self.preview_var.set(f"{op}({current})")
                self.calculate_scientific()
            return
            
        if op == "x²":
            if current != "":
                self.display_var.set(f"({current})^2")
                self.preview_var.set(f"({current})²")
                self.calculate_scientific()
            return
        elif op == "x³":
            if current != "":
                self.display_var.set(f"({current})^3")
                self.preview_var.set(f"({current})³")
                self.calculate_scientific()
            return
        elif op == "n!":
            if current != "":
                self.display_var.set(f"fact({current})")
                self.preview_var.set(f"({current})!")
                self.calculate_scientific()
            return

    def calculate_scientific(self):
        expr = self.display_var.get().strip()
        if not expr or expr == "Error":
            return
            
        try:
            def sin_deg(x): return math.sin(math.radians(x))
            def cos_deg(x): return math.cos(math.radians(x))
            def tan_deg(x):
                if math.isclose(math.cos(math.radians(x)), 0, abs_tol=1e-9):
                    raise ValueError
                return math.tan(math.radians(x))
                
            def log_10(x):
                if x <= 0: raise ValueError
                return math.log10(x)
                
            def ln_e(x):
                if x <= 0: raise ValueError
                return math.log(x)
                
            def sqrt_op(x):
                if x < 0: raise ValueError
                return math.sqrt(x)
                
            def fact_op(x):
                if x < 0 or not float(x).is_integer():
                    raise ValueError
                return math.factorial(int(x))
                
            cleaned = expr.replace("×", "*").replace("÷", "/").replace("^", "**")
            
            eval_namespace = {
                "sin": sin_deg,
                "cos": cos_deg,
                "tan": tan_deg,
                "log": log_10,
                "ln": ln_e,
                "sqrt": sqrt_op,
                "fact": fact_op,
                "pi": math.pi,
                "e": math.e
            }
            
            check_str = cleaned
            for key in eval_namespace.keys():
                check_str = check_str.replace(key, "")
            allowed = set("0123456789+-*/.() %*")
            for char in check_str:
                if char not in allowed:
                    raise ValueError
                    
            result = eval(cleaned, {"__builtins__": {}}, eval_namespace)
            
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 8)
            self.display_var.set(str(result))
            self.add_history(expr, str(result))
        except Exception:
            self.display_var.set("Error")

    # --- Module: Finance (GST, EMI, and Compound Interest) ---
    def build_finance(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Finance Hub", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=10)
        
        selector_frame = tk.Frame(self.center_pane, bg=theme["bg"])
        selector_frame.pack(fill="x", padx=40, pady=5)
        
        tk.Label(selector_frame, text="Select Tool:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["bg"], fg=theme["display_fg"]).pack(side="left")
        self.finance_tool_var = tk.StringVar(value="GST Calculator")
        finance_combo = ttk.Combobox(selector_frame, textvariable=self.finance_tool_var, values=["GST Calculator", "EMI Calculator", "Compound Interest"], state="readonly", font=self.scale_font("Segoe UI", 10))
        finance_combo.pack(side="left", padx=10)
        finance_combo.bind("<<ComboboxSelected>>", lambda e: self.rebuild_finance_form())
        
        self.finance_content = tk.Frame(self.center_pane, bg=theme["bg"])
        self.finance_content.pack(fill="both", expand=True, padx=40, pady=10)
        
        self.rebuild_finance_form()

    def rebuild_finance_form(self):
        for w in self.finance_content.winfo_children():
            w.destroy()
            
        theme = self.themes[self.current_theme]
        tool = self.finance_tool_var.get()
        
        form_frame = tk.Frame(self.finance_content, bg=theme["display_bg"], padx=20, pady=15)
        form_frame.pack(fill="x", pady=10)
        form_frame.columnconfigure(1, weight=1)
        
        colors = self.get_category_colors("op", theme)
        
        if tool == "GST Calculator":
            tk.Label(form_frame, text="Original Amount (₹):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=5)
            self.gst_amount_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.gst_amount_entry.grid(row=0, column=1, pady=5, padx=10, sticky="ew")
            self.gst_amount_entry.insert(0, "1000")
            
            tk.Label(form_frame, text="GST Rate (%):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=5)
            self.gst_rate_var = tk.StringVar(value="18")
            gst_rate_combo = ttk.Combobox(form_frame, textvariable=self.gst_rate_var, values=["5", "12", "18", "28"], state="readonly", font=self.scale_font("Segoe UI", 10))
            gst_rate_combo.grid(row=1, column=1, pady=5, padx=10, sticky="ew")
            
            calc_btn = HoverButton(
                self.finance_content, text="Calculate GST", font=self.scale_font("Segoe UI", 11, "bold"),
                normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
                command=self.calculate_gst
            )
            calc_btn.pack(pady=10)
            
            self.fin_results_frame = tk.Frame(self.finance_content, bg=theme["display_bg"], padx=20, pady=15)
            self.fin_results_frame.pack(fill="x", pady=5)
            self.fin_lbl1 = tk.Label(self.fin_results_frame, text="Net Price (Excl. GST): ₹1,000.00", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl1.pack(fill="x", pady=2)
            self.fin_lbl2 = tk.Label(self.fin_results_frame, text="GST Tax Amount (18%): ₹180.00", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl2.pack(fill="x", pady=2)
            self.fin_lbl3 = tk.Label(self.fin_results_frame, text="Total Price (Incl. GST): ₹1,180.00", font=self.scale_font("Segoe UI", 12, "bold"), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl3.pack(fill="x", pady=2)
            
        elif tool == "EMI Calculator":
            tk.Label(form_frame, text="Loan Amount (Principal ₹):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=4)
            self.emi_p_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.emi_p_entry.grid(row=0, column=1, pady=4, padx=10, sticky="ew")
            self.emi_p_entry.insert(0, "100000")
            
            tk.Label(form_frame, text="Annual Interest Rate (%):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=4)
            self.emi_r_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.emi_r_entry.grid(row=1, column=1, pady=4, padx=10, sticky="ew")
            self.emi_r_entry.insert(0, "8.5")
            
            tk.Label(form_frame, text="Tenure (Months):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=2, column=0, sticky="w", pady=4)
            self.emi_n_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.emi_n_entry.grid(row=2, column=1, pady=4, padx=10, sticky="ew")
            self.emi_n_entry.insert(0, "24")
            
            calc_btn = HoverButton(
                self.finance_content, text="Calculate EMI", font=self.scale_font("Segoe UI", 11, "bold"),
                normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
                command=self.calculate_emi
            )
            calc_btn.pack(pady=10)
            
            self.fin_results_frame = tk.Frame(self.finance_content, bg=theme["display_bg"], padx=20, pady=15)
            self.fin_results_frame.pack(fill="x", pady=5)
            self.fin_lbl1 = tk.Label(self.fin_results_frame, text="Monthly EMI: ₹0.00", font=self.scale_font("Segoe UI", 12, "bold"), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl1.pack(fill="x", pady=2)
            self.fin_lbl2 = tk.Label(self.fin_results_frame, text="Total Interest Payable: ₹0.00", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl2.pack(fill="x", pady=2)
            self.fin_lbl3 = tk.Label(self.fin_results_frame, text="Total Amount Payable: ₹0.00", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl3.pack(fill="x", pady=2)
            
        else:  # Compound Interest
            tk.Label(form_frame, text="Principal Amount (₹):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=4)
            self.ci_p_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.ci_p_entry.grid(row=0, column=1, pady=4, padx=10, sticky="ew")
            self.ci_p_entry.insert(0, "10000")
            
            tk.Label(form_frame, text="Interest Rate (% per year):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=4)
            self.ci_r_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.ci_r_entry.grid(row=1, column=1, pady=4, padx=10, sticky="ew")
            self.ci_r_entry.insert(0, "5")
            
            tk.Label(form_frame, text="Tenure (Years):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=2, column=0, sticky="w", pady=4)
            self.ci_t_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.ci_t_entry.grid(row=2, column=1, pady=4, padx=10, sticky="ew")
            self.ci_t_entry.insert(0, "5")
            
            tk.Label(form_frame, text="Compounding:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=3, column=0, sticky="w", pady=4)
            self.ci_freq_var = tk.StringVar(value="Annual")
            ci_combo = ttk.Combobox(form_frame, textvariable=self.ci_freq_var, values=["Annual", "Semi-Annual", "Quarterly", "Monthly"], state="readonly", font=self.scale_font("Segoe UI", 10))
            ci_combo.grid(row=3, column=1, pady=4, padx=10, sticky="ew")
            
            calc_btn = HoverButton(
                self.finance_content, text="Calculate Interest", font=self.scale_font("Segoe UI", 11, "bold"),
                normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
                command=self.calculate_compound_interest
            )
            calc_btn.pack(pady=10)
            
            self.fin_results_frame = tk.Frame(self.finance_content, bg=theme["display_bg"], padx=20, pady=15)
            self.fin_results_frame.pack(fill="x", pady=5)
            self.fin_lbl1 = tk.Label(self.fin_results_frame, text="Future Value (Total): ₹0.00", font=self.scale_font("Segoe UI", 12, "bold"), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl1.pack(fill="x", pady=2)
            self.fin_lbl2 = tk.Label(self.fin_results_frame, text="Interest Earned: ₹0.00", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl2.pack(fill="x", pady=2)
            self.fin_lbl3 = tk.Label(self.fin_results_frame, text="", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
            self.fin_lbl3.pack(fill="x", pady=2)

    def calculate_gst(self):
        try:
            orig = float(self.gst_amount_entry.get())
            rate = float(self.gst_rate_var.get())
            tax = orig * (rate / 100.0)
            total = orig + tax
            self.fin_lbl1.config(text=f"Net Price (Excl. GST): ₹{orig:,.2f}")
            self.fin_lbl2.config(text=f"GST Tax Amount ({int(rate)}%): ₹{tax:,.2f}")
            self.fin_lbl3.config(text=f"Total Price (Incl. GST): ₹{total:,.2f}")
        except ValueError:
            self.fin_lbl1.config(text="Error: Check amount input")

    def calculate_emi(self):
        try:
            p = float(self.emi_p_entry.get())
            r = float(self.emi_r_entry.get()) / (12 * 100)
            n = float(self.emi_n_entry.get())
            emi = (p * r * ((1 + r)**n)) / (((1 + r)**n) - 1)
            total_pay = emi * n
            total_int = total_pay - p
            self.fin_lbl1.config(text=f"Monthly EMI: ₹{emi:,.2f}")
            self.fin_lbl2.config(text=f"Total Interest Payable: ₹{total_int:,.2f}")
            self.fin_lbl3.config(text=f"Total Amount Payable: ₹{total_pay:,.2f}")
        except Exception:
            self.fin_lbl1.config(text="Error: Check parameters")

    def calculate_compound_interest(self):
        try:
            p = float(self.ci_p_entry.get())
            r = float(self.ci_r_entry.get()) / 100.0
            t = float(self.ci_t_entry.get())
            freq_str = self.ci_freq_var.get()
            
            freq_map = {"Annual": 1, "Semi-Annual": 2, "Quarterly": 4, "Monthly": 12}
            n = freq_map[freq_str]
            
            a = p * ((1 + r/n)**(n*t))
            interest = a - p
            
            self.fin_lbl1.config(text=f"Future Value (Total): ₹{a:,.2f}")
            self.fin_lbl2.config(text=f"Interest Earned: ₹{interest:,.2f}")
        except Exception:
            self.fin_lbl1.config(text="Error: Check input parameters")

    # --- Module: Statistical ---
    def build_statistical(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Statistical Calculator", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=15)
        
        form_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=20)
        form_frame.pack(padx=50, pady=10, fill="x")
        
        tk.Label(form_frame, text="Enter Numbers (separated by commas):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).pack(anchor="w")
        self.stat_input_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.stat_input_entry.pack(fill="x", pady=10)
        self.stat_input_entry.insert(0, "10, 20, 30, 40, 50")
        
        colors = self.get_category_colors("op", theme)
        calc_btn = HoverButton(
            self.center_pane, text="Compute Statistics", font=self.scale_font("Segoe UI", 11, "bold"),
            normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
            normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
            command=self.calculate_statistical
        )
        calc_btn.pack(pady=15)
        
        self.stat_results_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=20)
        self.stat_results_frame.pack(padx=50, pady=10, fill="x")
        
        self.stat_res_lbl1 = tk.Label(self.stat_results_frame, text="Mean: 30.00 | Median: 30.00 | Mode: 10", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
        self.stat_res_lbl1.pack(fill="x", pady=2)
        
        self.stat_res_lbl2 = tk.Label(self.stat_results_frame, text="Variance (Sample): 250.00 | Std Dev (Sample): 15.81", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
        self.stat_res_lbl2.pack(fill="x", pady=2)

    def calculate_statistical(self):
        try:
            raw = self.stat_input_entry.get()
            vals = [float(x.strip()) for x in raw.split(",") if x.strip()]
            if not vals: raise ValueError
            
            n = len(vals)
            mean_val = sum(vals) / n
            
            # Median
            s_vals = sorted(vals)
            if n % 2 == 1:
                median_val = s_vals[n // 2]
            else:
                median_val = (s_vals[(n // 2) - 1] + s_vals[n // 2]) / 2.0
                
            # Mode
            counts = {}
            for v in vals:
                counts[v] = counts.get(v, 0) + 1
            max_c = max(counts.values())
            modes = [k for k, v in counts.items() if v == max_c]
            mode_val = ", ".join(str(int(x) if x.is_integer() else x) for x in modes)
            
            # Variance
            sq_diff = sum((x - mean_val)**2 for x in vals)
            var_sample = sq_diff / (n - 1) if n > 1 else 0
            std_sample = math.sqrt(var_sample)
            
            self.stat_res_lbl1.config(text=f"Mean: {mean_val:,.2f} | Median: {median_val:,.2f} | Mode: {mode_val}")
            self.stat_res_lbl2.config(text=f"Variance (Sample): {var_sample:,.2f} | Std Dev (Sample): {std_sample:,.2f}")
        except Exception:
            self.stat_res_lbl1.config(text="Error: Invalid input format. Use numbers separated by commas.")
            self.stat_res_lbl2.config(text="")

    # --- Module: Retirement Planning ---
    def build_retirement(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Retirement Planner", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=10)
        
        form_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=15)
        form_frame.pack(padx=50, pady=10, fill="x")
        
        tk.Label(form_frame, text="Current Age:", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=4)
        self.ret_age_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.ret_age_entry.grid(row=0, column=1, pady=4, padx=10, sticky="ew")
        self.ret_age_entry.insert(0, "30")
        
        tk.Label(form_frame, text="Planned Retirement Age:", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=4)
        self.ret_target_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.ret_target_entry.grid(row=1, column=1, pady=4, padx=10, sticky="ew")
        self.ret_target_entry.insert(0, "60")
        
        tk.Label(form_frame, text="Monthly Savings (₹):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=2, column=0, sticky="w", pady=4)
        self.ret_savings_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.ret_savings_entry.grid(row=2, column=1, pady=4, padx=10, sticky="ew")
        self.ret_savings_entry.insert(0, "5000")
        
        tk.Label(form_frame, text="Expected Return (% / yr):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=3, column=0, sticky="w", pady=4)
        self.ret_return_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.ret_return_entry.grid(row=3, column=1, pady=4, padx=10, sticky="ew")
        self.ret_return_entry.insert(0, "10")
        
        tk.Label(form_frame, text="Expected Inflation (% / yr):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=4, column=0, sticky="w", pady=4)
        self.ret_inf_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.ret_inf_entry.grid(row=4, column=1, pady=4, padx=10, sticky="ew")
        self.ret_inf_entry.insert(0, "6")
        
        form_frame.columnconfigure(1, weight=1)
        
        colors = self.get_category_colors("op", theme)
        calc_btn = HoverButton(
            self.center_pane, text="Calculate Retirement Corpus", font=self.scale_font("Segoe UI", 11, "bold"),
            normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
            normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
            command=self.calculate_retirement
        )
        calc_btn.pack(pady=10)
        
        self.ret_results_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=15)
        self.ret_results_frame.pack(padx=50, pady=5, fill="x")
        
        self.ret_res_lbl1 = tk.Label(self.ret_results_frame, text="Invested Years: 30 | Total Principal: ₹1,800,000.00", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
        self.ret_res_lbl1.pack(fill="x", pady=2)
        
        self.ret_res_lbl2 = tk.Label(self.ret_results_frame, text="Estimated Nominal Value: ₹11,396,627.00", font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
        self.ret_res_lbl2.pack(fill="x", pady=2)
        
        self.ret_res_lbl3 = tk.Label(self.ret_results_frame, text="Real Purchasing Power (Inflation adjusted): ₹1,984,277.00", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"], anchor="w")
        self.ret_res_lbl3.pack(fill="x", pady=2)

    def calculate_retirement(self):
        try:
            curr_age = int(self.ret_age_entry.get())
            ret_age = int(self.ret_target_entry.get())
            savings = float(self.ret_savings_entry.get())
            returns = float(self.ret_return_entry.get())
            inflation = float(self.ret_inf_entry.get())
            
            years = ret_age - curr_age
            if years <= 0: raise ValueError
            
            total_principal = savings * 12 * years
            
            # Future Value of annuity compounded monthly
            rm = returns / (12 * 100)
            n_months = years * 12
            
            fv = savings * (((1 + rm)**n_months - 1) / rm) * (1 + rm)
            
            # Inflation adjusted real purchasing power
            real_fv = fv / ((1 + (inflation / 100.0)) ** years)
            
            self.ret_res_lbl1.config(text=f"Invested Years: {years} | Total Principal: ₹{total_principal:,.2f}")
            self.ret_res_lbl2.config(text=f"Estimated Nominal Value: ₹{fv:,.2f}")
            self.ret_res_lbl3.config(text=f"Real Purchasing Power (Inflation adjusted): ₹{real_fv:,.2f}")
        except Exception:
            self.ret_res_lbl1.config(text="Error: Check parameter inputs (Retirement age must be greater than current age)")
            self.ret_res_lbl2.config(text="")
            self.ret_res_lbl3.config(text="")

    # --- Module: Age Calculator ---
    def build_age_calc(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Age Calculator", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=15)
        
        form_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=20)
        form_frame.pack(padx=50, pady=10, fill="x")
        
        tk.Label(form_frame, text="Birth Year (YYYY):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=6)
        self.age_year_sb = tk.Spinbox(form_frame, from_=1900, to=2026, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.age_year_sb.grid(row=0, column=1, pady=6, padx=10, sticky="ew")
        self.age_year_sb.delete(0, "end")
        self.age_year_sb.insert(0, "1995")
        
        tk.Label(form_frame, text="Birth Month (1-12):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=6)
        self.age_month_sb = tk.Spinbox(form_frame, from_=1, to=12, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.age_month_sb.grid(row=1, column=1, pady=6, padx=10, sticky="ew")
        self.age_month_sb.delete(0, "end")
        self.age_month_sb.insert(0, "10")
        
        tk.Label(form_frame, text="Birth Day (1-31):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=2, column=0, sticky="w", pady=6)
        self.age_day_sb = tk.Spinbox(form_frame, from_=1, to=31, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.age_day_sb.grid(row=2, column=1, pady=6, padx=10, sticky="ew")
        self.age_day_sb.delete(0, "end")
        self.age_day_sb.insert(0, "15")
        
        form_frame.columnconfigure(1, weight=1)
        
        colors = self.get_category_colors("op", theme)
        calc_btn = HoverButton(
            self.center_pane, text="Calculate Age", font=self.scale_font("Segoe UI", 11, "bold"),
            normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
            normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
            command=self.calculate_age
        )
        calc_btn.pack(pady=15)
        
        self.age_result_lbl = tk.Label(self.center_pane, text="Result: Click Calculate", font=self.scale_font("Segoe UI", 14, "bold"), bg=theme["bg"], fg=theme["display_fg"])
        self.age_result_lbl.pack(pady=10)

    def calculate_age(self):
        try:
            by = int(self.age_year_sb.get())
            bm = int(self.age_month_sb.get())
            bd = int(self.age_day_sb.get())
            
            dob = datetime(by, bm, bd)
            today = datetime.now()
            
            if dob > today:
                self.age_result_lbl.config(text="Error: Birth date is in the future")
                return
                
            years = today.year - dob.year
            months = today.month - dob.month
            days = today.day - dob.day
            
            if days < 0:
                months -= 1
                prev_m = today.month - 1 if today.month > 1 else 12
                prev_y = today.year if today.month > 1 else today.year - 1
                if prev_m in [1, 3, 5, 7, 8, 10, 12]:
                    days_in_prev = 31
                elif prev_m in [4, 6, 9, 11]:
                    days_in_prev = 30
                else:
                    is_leap = (prev_y % 4 == 0 and prev_y % 100 != 0) or (prev_y % 400 == 0)
                    days_in_prev = 29 if is_leap else 28
                days += days_in_prev
                
            if months < 0:
                years -= 1
                months += 12
                
            self.age_result_lbl.config(text=f"Your Age is: {years} Years, {months} Months, {days} Days")
        except ValueError:
            self.age_result_lbl.config(text="Error: Check your date entries")

    # --- Module: Unit Converter ---
    def build_unit_conv(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Unit Converter", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=10)
        
        form_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=15)
        form_frame.pack(padx=50, pady=10, fill="x")
        
        tk.Label(form_frame, text="Category:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=5)
        self.unit_cat_var = tk.StringVar(value="Length")
        unit_cat_combo = ttk.Combobox(form_frame, textvariable=self.unit_cat_var, values=["Length", "Weight", "Area"], state="readonly", font=self.scale_font("Segoe UI", 11))
        unit_cat_combo.grid(row=0, column=1, pady=5, padx=10, sticky="ew")
        unit_cat_combo.bind("<<ComboboxSelected>>", self.on_unit_category_change)
        
        tk.Label(form_frame, text="Value:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=5)
        self.unit_val_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
        self.unit_val_entry.grid(row=1, column=1, pady=5, padx=10, sticky="ew")
        self.unit_val_entry.insert(0, "1")
        
        tk.Label(form_frame, text="From Unit:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=2, column=0, sticky="w", pady=5)
        self.unit_from_var = tk.StringVar()
        self.unit_from_combo = ttk.Combobox(form_frame, textvariable=self.unit_from_var, state="readonly", font=self.scale_font("Segoe UI", 11))
        self.unit_from_combo.grid(row=2, column=1, pady=5, padx=10, sticky="ew")
        
        tk.Label(form_frame, text="To Unit:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=3, column=0, sticky="w", pady=5)
        self.unit_to_var = tk.StringVar()
        self.unit_to_combo = ttk.Combobox(form_frame, textvariable=self.unit_to_var, state="readonly", font=self.scale_font("Segoe UI", 11))
        self.unit_to_combo.grid(row=3, column=1, pady=5, padx=10, sticky="ew")
        
        form_frame.columnconfigure(1, weight=1)
        
        self.update_unit_combos()
        
        colors = self.get_category_colors("op", theme)
        calc_btn = HoverButton(
            self.center_pane, text="Convert Unit", font=self.scale_font("Segoe UI", 11, "bold"),
            normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
            normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
            command=self.convert_unit
        )
        calc_btn.pack(pady=10)
        
        self.unit_result_lbl = tk.Label(self.center_pane, text="Result: 1000.00 Meter", font=self.scale_font("Segoe UI", 15, "bold"), bg=theme["bg"], fg=theme["display_fg"])
        self.unit_result_lbl.pack(pady=10)

    def on_unit_category_change(self, event):
        self.update_unit_combos()

    def update_unit_combos(self):
        cat = self.unit_cat_var.get()
        if cat == "Length":
            vals = ["Meter (m)", "Kilometer (km)", "Mile (mi)", "Inch (in)"]
        elif cat == "Weight":
            vals = ["Kilogram (kg)", "Gram (g)", "Pound (lb)", "Ounce (oz)"]
        else:
            vals = ["Sq Meter (m²)", "Sq Feet (ft²)", "Acre"]
            
        self.unit_from_combo.config(values=vals)
        self.unit_to_combo.config(values=vals)
        self.unit_from_var.set(vals[0])
        self.unit_to_var.set(vals[1] if len(vals) > 1 else vals[0])

    def convert_unit(self):
        cat = self.unit_cat_var.get()
        try:
            val = float(self.unit_val_entry.get())
            u_from = self.unit_from_var.get()
            u_to = self.unit_to_var.get()
            
            factors = {
                "Length": {
                    "Meter (m)": 1.0, "Kilometer (km)": 1000.0, "Mile (mi)": 1609.344, "Inch (in)": 0.0254
                },
                "Weight": {
                    "Kilogram (kg)": 1000.0, "Gram (g)": 1.0, "Pound (lb)": 453.59237, "Ounce (oz)": 28.349523
                },
                "Area": {
                    "Sq Meter (m²)": 1.0, "Sq Feet (ft²)": 0.092903, "Acre": 4046.856
                }
            }
            
            base_val = val * factors[cat][u_from]
            target_val = base_val / factors[cat][u_to]
            
            cleaned_unit = u_to.split(" (")[0]
            self.unit_result_lbl.config(text=f"Result: {target_val:,.4f} {cleaned_unit}")
        except Exception:
            self.unit_result_lbl.config(text="Error: Check parameters")

    # --- Module: Health Calculator (BMI, Calories, Water) ---
    def build_health(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Health Hub", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=10)
        
        selector_frame = tk.Frame(self.center_pane, bg=theme["bg"])
        selector_frame.pack(fill="x", padx=40, pady=5)
        
        tk.Label(selector_frame, text="Select Tool:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["bg"], fg=theme["display_fg"]).pack(side="left")
        self.health_tool_var = tk.StringVar(value="BMI Calculator")
        health_combo = ttk.Combobox(selector_frame, textvariable=self.health_tool_var, values=["BMI Calculator", "Daily Calories", "Daily Water Intake"], state="readonly", font=self.scale_font("Segoe UI", 10))
        health_combo.pack(side="left", padx=10)
        health_combo.bind("<<ComboboxSelected>>", lambda e: self.rebuild_health_form())
        
        self.health_content = tk.Frame(self.center_pane, bg=theme["bg"])
        self.health_content.pack(fill="both", expand=True, padx=40, pady=10)
        
        self.rebuild_health_form()

    def rebuild_health_form(self):
        for w in self.health_content.winfo_children():
            w.destroy()
            
        theme = self.themes[self.current_theme]
        tool = self.health_tool_var.get()
        
        form_frame = tk.Frame(self.health_content, bg=theme["display_bg"], padx=20, pady=15)
        form_frame.pack(fill="x", pady=10)
        form_frame.columnconfigure(1, weight=1)
        
        colors = self.get_category_colors("op", theme)
        
        if tool == "BMI Calculator":
            tk.Label(form_frame, text="Weight (kg):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=6)
            self.bmi_w_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.bmi_w_entry.grid(row=0, column=1, pady=6, padx=10, sticky="ew")
            self.bmi_w_entry.insert(0, "70")
            
            tk.Label(form_frame, text="Height (cm):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=6)
            self.bmi_h_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.bmi_h_entry.grid(row=1, column=1, pady=6, padx=10, sticky="ew")
            self.bmi_h_entry.insert(0, "175")
            
            calc_btn = HoverButton(
                self.health_content, text="Calculate BMI", font=self.scale_font("Segoe UI", 11, "bold"),
                normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
                command=self.calculate_bmi
            )
            calc_btn.pack(pady=10)
            
            self.health_res_lbl = tk.Label(self.health_content, text="BMI: 22.86 (Normal weight)", font=self.scale_font("Segoe UI", 15, "bold"), bg=theme["bg"], fg=theme["display_fg"])
            self.health_res_lbl.pack(pady=10)
            
        elif tool == "Daily Calories":
            tk.Label(form_frame, text="Gender:", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=4)
            self.cal_gender_var = tk.StringVar(value="Male")
            cal_gender_combo = ttk.Combobox(form_frame, textvariable=self.cal_gender_var, values=["Male", "Female"], state="readonly", font=self.scale_font("Segoe UI", 10))
            cal_gender_combo.grid(row=0, column=1, pady=4, padx=10, sticky="ew")
            
            tk.Label(form_frame, text="Age (Years):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=4)
            self.cal_age_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.cal_age_entry.grid(row=1, column=1, pady=4, padx=10, sticky="ew")
            self.cal_age_entry.insert(0, "30")
            
            tk.Label(form_frame, text="Weight (kg):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=2, column=0, sticky="w", pady=4)
            self.cal_weight_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.cal_weight_entry.grid(row=2, column=1, pady=4, padx=10, sticky="ew")
            self.cal_weight_entry.insert(0, "70")
            
            tk.Label(form_frame, text="Height (cm):", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=3, column=0, sticky="w", pady=4)
            self.cal_height_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.cal_height_entry.grid(row=3, column=1, pady=4, padx=10, sticky="ew")
            self.cal_height_entry.insert(0, "175")
            
            tk.Label(form_frame, text="Activity:", font=self.scale_font("Segoe UI", 10, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=4, column=0, sticky="w", pady=4)
            self.cal_act_var = tk.StringVar(value="Moderate")
            cal_act_combo = ttk.Combobox(form_frame, textvariable=self.cal_act_var, values=["Sedentary", "Light", "Moderate", "Active"], state="readonly", font=self.scale_font("Segoe UI", 10))
            cal_act_combo.grid(row=4, column=1, pady=4, padx=10, sticky="ew")
            
            calc_btn = HoverButton(
                self.health_content, text="Calculate Calories", font=self.scale_font("Segoe UI", 11, "bold"),
                normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
                command=self.calculate_calories
            )
            calc_btn.pack(pady=10)
            
            self.health_res_lbl = tk.Label(self.health_content, text="Maintenance Calories: 2,230 kcal / day", font=self.scale_font("Segoe UI", 14, "bold"), bg=theme["bg"], fg=theme["display_fg"])
            self.health_res_lbl.pack(pady=10)
            
        else:  # Daily Water Intake
            tk.Label(form_frame, text="Weight (kg):", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=6)
            self.water_w_entry = tk.Entry(form_frame, font=self.scale_font("Segoe UI", 11), bg=theme["bg"], fg=theme["display_fg"], bd=1, relief="solid")
            self.water_w_entry.grid(row=0, column=1, pady=6, padx=10, sticky="ew")
            self.water_w_entry.insert(0, "70")
            
            tk.Label(form_frame, text="Daily Activity:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=1, column=0, sticky="w", pady=6)
            self.water_act_var = tk.StringVar(value="Moderate")
            water_act_combo = ttk.Combobox(form_frame, textvariable=self.water_act_var, values=["Low", "Moderate", "High"], state="readonly", font=self.scale_font("Segoe UI", 11))
            water_act_combo.grid(row=1, column=1, pady=6, padx=10, sticky="ew")
            
            calc_btn = HoverButton(
                self.health_content, text="Calculate Water Intake", font=self.scale_font("Segoe UI", 11, "bold"),
                normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
                command=self.calculate_water
            )
            calc_btn.pack(pady=10)
            
            self.health_res_lbl = tk.Label(self.health_content, text="Water Target: 2.95 Liters / day", font=self.scale_font("Segoe UI", 15, "bold"), bg=theme["bg"], fg=theme["display_fg"])
            self.health_res_lbl.pack(pady=10)

    def calculate_bmi(self):
        try:
            w = float(self.bmi_w_entry.get())
            h = float(self.bmi_h_entry.get()) / 100.0
            bmi = w / (h * h)
            
            if bmi < 18.5: stat = "Underweight"
            elif bmi < 25: stat = "Normal weight"
            elif bmi < 30: stat = "Overweight"
            else: stat = "Obese"
            
            self.health_res_lbl.config(text=f"BMI: {bmi:.2f} ({stat})")
        except Exception:
            self.health_res_lbl.config(text="Error: Check inputs")

    def calculate_calories(self):
        try:
            gender = self.cal_gender_var.get()
            age = float(self.cal_age_entry.get())
            w = float(self.cal_weight_entry.get())
            h = float(self.cal_height_entry.get())
            act = self.cal_act_var.get()
            
            # Mifflin-St Jeor Equation
            if gender == "Male":
                bmr = (10 * w) + (6.25 * h) - (5 * age) + 5
            else:
                bmr = (10 * w) + (6.25 * h) - (5 * age) - 161
                
            act_factors = {"Sedentary": 1.2, "Light": 1.375, "Moderate": 1.55, "Active": 1.725}
            tdee = bmr * act_factors[act]
            
            self.health_res_lbl.config(text=f"Maintenance Calories: {tdee:,.0f} kcal / day\n(BMR: {bmr:,.0f} kcal)")
        except Exception:
            self.health_res_lbl.config(text="Error: Check parameters")

    def calculate_water(self):
        try:
            w = float(self.water_w_entry.get())
            act = self.water_act_var.get()
            
            # Baseline: 35ml per kg of bodyweight
            water = w * 0.035
            
            # Activity adjustments
            if act == "Moderate": water += 0.5
            elif act == "High": water += 1.0
            
            self.health_res_lbl.config(text=f"Water Target: {water:,.2f} Liters / day")
        except Exception:
            self.health_res_lbl.config(text="Error: Check weight input")

    # --- Module: History ---
    def build_history(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Calculation History", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=15)
        
        history_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=20)
        history_frame.pack(padx=50, pady=10, fill="both", expand=True)
        
        self.history_listbox = tk.Listbox(
            history_frame,
            font=self.scale_font("Consolas", 11),
            bg=theme["bg"],
            fg=theme["display_fg"],
            bd=0,
            highlightthickness=0,
            selectbackground=theme["btn_op_bg"],
            selectforeground=theme["btn_op_fg"]
        )
        self.history_listbox.pack(side="left", fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(history_frame, orient="vertical", command=self.history_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.history_listbox.config(yscrollcommand=scrollbar.set)
        
        # Populate history
        if not self.history_log:
            self.history_listbox.insert(tk.END, "No recent calculations found.")
        else:
            for idx, item in enumerate(reversed(self.history_log)):
                line = f"[{item['time']}] {item['expr']} = {item['res']}"
                self.history_listbox.insert(tk.END, line)
                
        self.history_listbox.bind("<Double-Button-1>", self.on_history_double_click)
        
        btn_frame = tk.Frame(self.center_pane, bg=theme["bg"])
        btn_frame.pack(pady=15)
        
        colors = self.get_category_colors("spec", theme)
        clear_btn = HoverButton(
            btn_frame, text="Clear Logs", font=self.scale_font("Segoe UI", 11, "bold"),
            normal_bg=colors["normal_bg"], hover_bg=colors["hover_bg"], active_bg=colors["active_bg"],
            normal_fg=colors["normal_fg"], hover_fg=colors["hover_fg"], active_fg=colors["active_fg"],
            command=self.clear_history
        )
        clear_btn.pack()

    def on_history_double_click(self, event):
        try:
            sel_idx = self.history_listbox.curselection()[0]
            sel_text = self.history_listbox.get(sel_idx)
            if "=" in sel_text:
                result_part = sel_text.split("=")[1].strip()
                # Copy selected result to system clipboard
                self.root.clipboard_clear()
                self.root.clipboard_append(result_part)
        except IndexError:
            pass

    def clear_history(self):
        self.history_log.clear()
        self.rebuild_center()

    # --- Module: Settings ---
    def build_settings(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Settings & Config", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=15)
        
        card = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=20)
        card.pack(padx=50, pady=10, fill="x")
        
        tk.Label(card, text="Interface Font Scaling:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).grid(row=0, column=0, sticky="w", pady=10)
        
        scales = {"Standard (100%)": 1.0, "Medium (120%)": 1.2, "Large (140%)": 1.4, "Extra Large (160%)": 1.6}
        current_scale_lbl = [k for k, v in scales.items() if v == self.font_scale][0]
        
        self.settings_scale_var = tk.StringVar(value=current_scale_lbl)
        scale_combo = ttk.Combobox(card, textvariable=self.settings_scale_var, values=list(scales.keys()), state="readonly", font=self.scale_font("Segoe UI", 10))
        scale_combo.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        scale_combo.bind("<<ComboboxSelected>>", self.on_scale_selected)
        
        card.columnconfigure(1, weight=1)
        
        credit_card = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=20)
        credit_card.pack(padx=50, pady=10, fill="x")
        
        tk.Label(credit_card, text="Credits & Build Version", font=self.scale_font("Segoe UI", 12, "bold"), bg=theme["display_bg"], fg=theme["btn_op_bg"]).pack(anchor="w", pady=(0, 5))
        tk.Label(credit_card, text="Smart Multi-Purpose Calculator v2.0.0\nCreated using Python and Tkinter UI Engine.\nFully optimized for high-density Windows screens.", font=self.scale_font("Segoe UI", 10), bg=theme["display_bg"], fg=theme["display_fg"], justify="left").pack(anchor="w")

    def on_scale_selected(self, event):
        scales = {"Standard (100%)": 1.0, "Medium (120%)": 1.2, "Large (140%)": 1.4, "Extra Large (160%)": 1.6}
        self.font_scale = scales[self.settings_scale_var.get()]
        
        # Redraw everything to apply font scaling
        self.left_sidebar.destroy()
        self.right_sidebar.destroy()
        self.center_pane.destroy()
        
        self.setup_ui_layout()
        self.configure_combo_styles()
        self.rebuild_center()

    # --- Module: Target Audience (Interactive Recommendations) ---
    def build_target_audience(self):
        theme = self.themes[self.current_theme]
        
        lbl = tk.Label(self.center_pane, text="Target Audience Profiles", font=self.scale_font("Segoe UI", 18, "bold"), bg=theme["bg"], fg=theme["btn_op_bg"])
        lbl.pack(pady=10)
        
        card = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=15)
        card.pack(padx=40, pady=5, fill="x")
        
        tk.Label(card, text="Select Your Profile:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).pack(side="left")
        self.audience_profile_var = tk.StringVar(value="Financial Planner")
        profile_combo = ttk.Combobox(card, textvariable=self.audience_profile_var, values=["Financial Planner", "Student / Analyst", "Health Enthusiast", "Engineer / Scientist"], state="readonly", font=self.scale_font("Segoe UI", 10))
        profile_combo.pack(side="left", padx=10)
        profile_combo.bind("<<ComboboxSelected>>", lambda e: self.rebuild_audience_details())
        
        self.audience_detail_frame = tk.Frame(self.center_pane, bg=theme["display_bg"], padx=20, pady=20)
        self.audience_detail_frame.pack(padx=40, pady=15, fill="both", expand=True)
        
        self.rebuild_audience_details()

    def rebuild_audience_details(self):
        for w in self.audience_detail_frame.winfo_children():
            w.destroy()
            
        theme = self.themes[self.current_theme]
        profile = self.audience_profile_var.get()
        
        colors = self.get_category_colors("op", theme)
        
        desc = ""
        recs = []
        
        if profile == "Financial Planner":
            desc = "Designed to assist in budgeting, tax forecasting, loan EMI evaluation, and compound interest calculations for rapid investment projections."
            recs = [("Finance Hub", "Finance"), ("Retirement Planner", "Retirement Planning"), ("Basic Calculator", "Basic Calculator")]
        elif profile == "Student / Analyst":
            desc = "Optimized for algebra, statistical processing, basic math homework, list evaluations (mean/median/std dev), and standard calculation steps."
            recs = [("Statistical Hub", "Statistical"), ("Basic Calculator", "Basic Calculator"), ("Unit Converter", "Unit Converter")]
        elif profile == "Health Enthusiast":
            desc = "Tailored to calculate healthy metrics, including Body Mass Index (BMI), daily calorie maintenance numbers, and hydration intake estimates."
            recs = [("Health Hub", "Health Calculator"), ("Age Calculator", "Age Calculator")]
        else:  # Engineer / Scientist
            desc = "Built for handling complex math, trigs, logs, factorials, scientific constants (e, pi), and advanced physical unit conversions."
            recs = [("Scientific Hub", "Scientific Calculator"), ("Unit Converter", "Unit Converter"), ("Statistical Calculator", "Statistical")]
            
        tk.Label(self.audience_detail_frame, text=f"Profile: {profile}", font=self.scale_font("Segoe UI", 14, "bold"), bg=theme["display_bg"], fg=theme["btn_op_bg"]).pack(anchor="w", pady=(0, 5))
        tk.Label(self.audience_detail_frame, text=desc, font=self.scale_font("Segoe UI", 11), bg=theme["display_bg"], fg=theme["display_fg"], justify="left", wraplength=450).pack(anchor="w", pady=5)
        
        tk.Label(self.audience_detail_frame, text="Recommended Utilities for You:", font=self.scale_font("Segoe UI", 11, "bold"), bg=theme["display_bg"], fg=theme["display_fg"]).pack(anchor="w", pady=(15, 8))
        
        for display_name, internal_name in recs:
            btn = HoverButton(
                self.audience_detail_frame,
                text=f"👉 Open {display_name}",
                font=self.scale_font("Segoe UI", 10, "bold"),
                normal_bg=colors["normal_bg"],
                hover_bg=colors["hover_bg"],
                active_bg=colors["active_bg"],
                normal_fg=colors["normal_fg"],
                hover_fg=colors["hover_fg"],
                active_fg=colors["active_fg"],
                command=lambda dest=internal_name: self.navigation_click(dest)
            )
            btn.pack(anchor="w", pady=4, padx=10, ipady=2)


if __name__ == "__main__":
    print("Initializing Smart Multi-Purpose Calculator...")
    root = tk.Tk()
    app = SmartMultiCalculator(root)
    print("Application successfully initialized and running.")
    root.mainloop()
