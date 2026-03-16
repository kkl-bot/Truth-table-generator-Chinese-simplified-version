import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import sys
import os

# 确保当前目录在Python路径中，以便导入之前的模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入之前定义的真值表计算器函数
try:
    # 假设你的真值表计算器代码保存在一个文件中
    # 根据你的实际模块名修改这里的导入
    from calculator_1 import (
        logical_mathematics,
        operator_processor,
        variable_processor
    )
except ImportError as e:
    messagebox.showerror("导入错误",
                         f"无法导入真值表计算器模块:\n{str(e)}\n\n请确保calculator.py文件存在且包含必要的函数。")
    sys.exit(1)


class TruthTableCalculatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("逻辑表达式真值表计算器")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')

        # 设置窗口图标（如果有的话）
        try:
            self.root.iconbitmap('calculator.ico')
        except:
            pass

        self.create_widgets()
        self.setup_styles()

    def setup_styles(self):
        """设置GUI样式"""
        style = ttk.Style()
        style.theme_use('clam')

        # 自定义样式
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        style.configure('Heading.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Result.TLabel', font=('Courier', 10))

        # 配置LabelFrame样式
        style.configure('TLabelframe', background='#f0f0f0')
        style.configure('TLabelframe.Label', background='#f0f0f0')

    def create_widgets(self):
        """创建所有GUI部件"""

        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)

        # 标题
        title_label = ttk.Label(
            main_frame,
            text="逻辑表达式真值表计算器",
            style='Title.TLabel'
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # 操作符说明
        ops_frame = ttk.LabelFrame(main_frame, text="支持的操作符", padding="10")
        ops_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))

        ops_text = """&    : 与 (AND)
|    : 或 (OR)
~    : 非 (NOT) - 可放在变量前，如 ~P
->   : 蕴含 (IMPLIES)
<->  : 等价 (IFF)
^    : 异或 (XOR)"""

        # 修复：使用 tk.Frame 而不是 ttk.LabelFrame 的 background
        ops_label_frame = tk.Frame(ops_frame, bg=self.root.cget('bg'))
        ops_label_frame.pack(fill=tk.BOTH, expand=True)

        ops_label = tk.Text(ops_label_frame, height=6, width=40, font=('Courier', 10))
        ops_label.insert('1.0', ops_text)
        ops_label.configure(state='disabled', bg=self.root.cget('bg'), relief='flat')
        ops_label.pack(fill=tk.BOTH, expand=True)

        # 示例表达式
        examples_frame = ttk.LabelFrame(main_frame, text="示例表达式", padding="10")
        examples_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(0, 10), padx=(10, 0))

        examples_text = """P & Q
P | (Q & R)
P -> Q
~P & (Q | R)
(P & Q) <-> (R | S)"""

        # 修复：使用 tk.Frame 而不是 ttk.LabelFrame 的 background
        examples_label_frame = tk.Frame(examples_frame, bg=self.root.cget('bg'))
        examples_label_frame.pack(fill=tk.BOTH, expand=True)

        examples_label = tk.Text(examples_label_frame, height=6, width=30, font=('Courier', 10))
        examples_label.insert('1.0', examples_text)
        examples_label.configure(state='disabled', bg=self.root.cget('bg'), relief='flat')
        examples_label.pack(fill=tk.BOTH, expand=True)

        # 输入区域
        input_frame = ttk.LabelFrame(main_frame, text="输入逻辑表达式", padding="10")
        input_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 10))

        # 表达式输入
        ttk.Label(input_frame, text="请输入逻辑表达式:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        self.expression_var = tk.StringVar()
        self.expression_entry = ttk.Entry(input_frame, textvariable=self.expression_var, width=60)
        self.expression_entry.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 绑定回车键
        self.expression_entry.bind('<Return>', lambda e: self.calculate_truth_table())

        # 变量输入（可选）
        ttk.Label(input_frame, text="指定变量（可选，用逗号分隔）:").grid(row=2, column=0, sticky=tk.W, pady=(0, 5))

        self.variables_var = tk.StringVar()
        self.variables_entry = ttk.Entry(input_frame, textvariable=self.variables_var, width=60)
        self.variables_entry.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 按钮
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=4, column=0, pady=(10, 0))

        self.calc_button = ttk.Button(
            button_frame,
            text="计算真值表",
            command=self.calculate_truth_table,
            width=15
        )
        self.calc_button.grid(row=0, column=0, padx=(0, 10))

        self.clear_button = ttk.Button(
            button_frame,
            text="清空",
            command=self.clear_all,
            width=15
        )
        self.clear_button.grid(row=0, column=1, padx=(0, 10))

        self.example_button = ttk.Button(
            button_frame,
            text="加载示例",
            command=self.load_example,
            width=15
        )
        self.example_button.grid(row=0, column=2)

        # 结果显示区域
        result_frame = ttk.LabelFrame(main_frame, text="计算结果", padding="10")
        result_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))

        # 配置结果框架的网格权重
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)

        # 创建带滚动条的文本框显示结果
        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            width=100,
            height=20,
            font=('Courier', 10),
            wrap=tk.NONE
        )
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 添加水平和垂直滚动条
        h_scrollbar = ttk.Scrollbar(result_frame, orient=tk.HORIZONTAL, command=self.result_text.xview)
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        self.result_text.configure(xscrollcommand=h_scrollbar.set)

        # 底部状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪 - 请输入逻辑表达式")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))

        # 设置输入框焦点
        self.expression_entry.focus()

    def calculate_truth_table(self):
        """计算并显示真值表"""
        expression = self.expression_var.get().strip()

        if not expression:
            messagebox.showwarning("输入错误", "请输入逻辑表达式！")
            self.expression_entry.focus()
            return

        try:
            self.status_var.set("正在解析表达式...")
            self.root.update()

            # 获取用户指定的变量（如果有）
            user_vars_input = self.variables_var.get().strip()
            user_vars = []
            if user_vars_input:
                user_vars = [v.strip() for v in user_vars_input.split(',') if v.strip()]

            # 清空结果显示区域
            self.result_text.delete(1.0, tk.END)

            # 显示正在计算的信息
            self.result_text.insert(tk.END, f"表达式: {expression}\n")
            self.result_text.insert(tk.END, "=" * 80 + "\n\n")

            # 使用完整的真值表计算器
            self.calculate_with_full_module(expression, user_vars)

            self.status_var.set("计算完成")

        except Exception as e:
            error_msg = f"计算过程中出现错误: {str(e)}"
            self.result_text.insert(tk.END, f"\n错误: {error_msg}\n")
            self.status_var.set("计算出错")
            messagebox.showerror("计算错误", error_msg)

    def calculate_with_full_module(self, expression, user_vars):
        """使用完整的真值表计算器模块"""
        # 解析表达式获取变量
        parsed_vars, operators = operator_processor(expression)

        # 确定使用的变量列表
        if user_vars:
            # 检查用户指定的变量是否包含所有解析出的变量
            if not all(var in user_vars for var in parsed_vars):
                messagebox.showwarning(
                    "变量不匹配",
                    f"解析出的变量 {parsed_vars} 不在指定的变量 {user_vars} 中。\n"
                    f"将使用解析出的变量。"
                )
                variables = parsed_vars
            else:
                variables = user_vars
        else:
            variables = parsed_vars

        self.result_text.insert(tk.END, f"变量: {variables}\n")
        self.result_text.insert(tk.END, f"操作符序列: {operators[:10]}")
        if len(operators) > 10:
            self.result_text.insert(tk.END, "...")
        self.result_text.insert(tk.END, "\n\n")

        # 生成真值表
        self.status_var.set("正在生成真值表...")
        self.root.update()

        truth_table = variable_processor(variables, expression)

        if not truth_table:
            self.result_text.insert(tk.END, "无法生成真值表\n")
            return

        # 显示真值表
        self.display_truth_table(variables, truth_table)

        # 分析结果
        self.analyze_results(truth_table)

    def display_truth_table(self, variables, truth_table):
        """在文本框中显示真值表"""
        # 创建表头
        header = variables + ["结果"]
        header_line = " | ".join(header)
        separator = "-" * len(header_line)

        self.result_text.insert(tk.END, "真值表:\n")
        self.result_text.insert(tk.END, separator + "\n")
        self.result_text.insert(tk.END, header_line + "\n")
        self.result_text.insert(tk.END, separator + "\n")

        # 添加数据行
        for row in truth_table:
            if len(row) == len(variables) + 1:
                row_display = []
                for val in row:
                    if isinstance(val, bool):
                        row_display.append("T" if val else "F")
                    else:
                        row_display.append(str(val))
                self.result_text.insert(tk.END, " | ".join(row_display) + "\n")

        self.result_text.insert(tk.END, separator + "\n\n")

    def analyze_results(self, truth_table):
        """分析真值表结果"""
        if not truth_table:
            return

        # 提取结果列（最后一列）
        results = []
        for row in truth_table:
            if len(row) > 0:
                result_val = row[-1]
                if isinstance(result_val, bool):
                    results.append(result_val)

        if not results:
            self.result_text.insert(tk.END, "警告: 无法分析结果（结果列包含非布尔值）\n")
            return

        true_count = sum(results)
        false_count = len(results) - true_count

        self.result_text.insert(tk.END, "分析结果:\n")
        self.result_text.insert(tk.END, "=" * 40 + "\n")
        self.result_text.insert(tk.END, f"总行数: {len(results)}\n")
        self.result_text.insert(tk.END, f"真值数: {true_count}\n")
        self.result_text.insert(tk.END, f"假值数: {false_count}\n")

        if true_count == len(results):
            self.result_text.insert(tk.END, "✅ 这是一个永真式 (Tautology)\n")
        elif false_count == len(results):
            self.result_text.insert(tk.END, "❌ 这是一个矛盾式 (Contradiction)\n")
        else:
            self.result_text.insert(tk.END, "⚠️  这是一个可满足式 (Contingency)\n")

        true_percent = (true_count / len(results)) * 100
        self.result_text.insert(tk.END, f"真值比例: {true_percent:.1f}%\n")

    def clear_all(self):
        """清空所有输入和结果显示"""
        self.expression_var.set("")
        self.variables_var.set("")
        self.result_text.delete(1.0, tk.END)
        self.status_var.set("已清空 - 请输入新的表达式")
        self.expression_entry.focus()

    def load_example(self):
        """加载示例表达式"""
        examples = [
            "P & Q",
            "P | (Q & R)",
            "P -> Q",
            "~P & (Q | R)",
            "(P & Q) <-> (R | S)"
        ]

        # 创建一个简单的对话框选择示例
        example_dialog = tk.Toplevel(self.root)
        example_dialog.title("选择示例")
        example_dialog.geometry("300x300")
        example_dialog.transient(self.root)
        example_dialog.grab_set()

        ttk.Label(example_dialog, text="选择一个示例表达式:").pack(pady=10)

        listbox = tk.Listbox(example_dialog, height=10)
        for example in examples:
            listbox.insert(tk.END, example)
        listbox.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        def select_example():
            selection = listbox.curselection()
            if selection:
                selected_expr = listbox.get(selection[0])
                self.expression_var.set(selected_expr)
                example_dialog.destroy()
                self.expression_entry.focus()

        button_frame = ttk.Frame(example_dialog)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="选择", command=select_example).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=example_dialog.destroy).pack(side=tk.LEFT, padx=5)

        # 绑定双击选择
        listbox.bind('<Double-Button-1>', lambda e: select_example())

        # 居中对话框
        example_dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (example_dialog.winfo_width() // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (example_dialog.winfo_height() // 2)
        example_dialog.geometry(f"+{x}+{y}")

def load_icon_safe(root, icon_name="icon.ico"):
    """安全加载图标，支持内嵌和外部文件"""
    try:
        # 方法1: 尝试从PyInstaller资源加载
        if hasattr(sys, '_MEIPASS'):
            icon_path = os.path.join(sys._MEIPASS, icon_name)
            if os.path.exists(icon_path):
                root.iconbitmap(icon_path)
                return True

        # 方法2: 尝试从当前目录加载
        icon_path = os.path.join(os.path.dirname(__file__), icon_name)
        if os.path.exists(icon_path):
            root.iconbitmap(icon_path)
            return True

        # 方法3: 尝试相对路径
        if os.path.exists(icon_name):
            root.iconbitmap(icon_name)
            return True

    except Exception as e:
        print(f"图标加载失败（不影响使用）: {e}")

    return False


# 在主程序中使用
root = tk.Tk()
load_icon_safe(root, "calculator.ico")  # 根据您的图标文件名修改

def main():
    """主函数"""
    root = tk.Tk()
    app = TruthTableCalculatorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()