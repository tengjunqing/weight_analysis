"""桌面 GUI 程序模块。

提供体重数据查看、图表展示和数据录入功能。
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import Any, Optional

from .data import DataStore
from .models import WeightRecord


class WeightGUI:
    """体重分析桌面 GUI 程序。"""

    def __init__(self) -> None:
        """初始化 GUI 程序。"""
        self.root = tk.Tk()
        self.root.title("体重分析智能体")
        self.root.geometry("800x600")

        # 设置中文字体
        self.font_family = "Microsoft YaHei"
        self.default_font = (self.font_family, 10)
        self.title_font = (self.font_family, 16, "bold")
        self.button_font = (self.font_family, 11)

        # 数据存储
        self.store = DataStore()

        # matplotlib 相关（延迟导入）
        self.fig: Optional[Any] = None
        self.canvas_widget: Optional[tk.Widget] = None

        # 设置界面
        self._setup_ui()

    def _setup_ui(self) -> None:
        """设置用户界面。"""
        # 顶部标题栏
        title_frame = tk.Frame(self.root, bg="#2196F3", height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(
            title_frame,
            text="体重分析智能体",
            font=self.title_font,
            bg="#2196F3",
            fg="white",
        )
        title_label.pack(expand=True)

        # 主内容区域
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 左侧按钮区域
        left_frame = tk.Frame(main_frame, width=150)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_frame.pack_propagate(False)

        # 功能按钮
        btn_data = tk.Button(
            left_frame,
            text="查看数据",
            font=self.button_font,
            command=self._show_data_view,
            bg="#4CAF50",
            fg="white",
            relief=tk.FLAT,
            padx=20,
            pady=10,
        )
        btn_data.pack(fill=tk.X, pady=(0, 5))

        btn_chart = tk.Button(
            left_frame,
            text="查看图表",
            font=self.button_font,
            command=self._show_chart_view,
            bg="#FF9800",
            fg="white",
            relief=tk.FLAT,
            padx=20,
            pady=10,
        )
        btn_chart.pack(fill=tk.X, pady=(0, 5))

        btn_add = tk.Button(
            left_frame,
            text="添加记录",
            font=self.button_font,
            command=self._show_add_view,
            bg="#9C27B0",
            fg="white",
            relief=tk.FLAT,
            padx=20,
            pady=10,
        )
        btn_add.pack(fill=tk.X)

        # 右侧内容区域
        self.content_frame = tk.Frame(main_frame, bg="white", relief=tk.GROOVE, bd=1)
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 默认显示数据视图
        self._show_data_view()

    def _clear_content(self) -> None:
        """清除内容区域。"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        # 清理 matplotlib 资源
        if self.fig is not None:
            try:
                import matplotlib.pyplot as plt
                plt.close(self.fig)
            except Exception:
                pass
            self.fig = None

    def _show_data_view(self) -> None:
        """显示数据表格视图。"""
        self._clear_content()

        # 标题
        title = tk.Label(
            self.content_frame,
            text="体重记录",
            font=(self.font_family, 14, "bold"),
            bg="white",
        )
        title.pack(pady=10)

        # 获取数据
        records = self.store.get_all_records()

        if not records:
            empty_label = tk.Label(
                self.content_frame,
                text="暂无数据，请先添加体重记录",
                font=self.default_font,
                bg="white",
                fg="gray",
            )
            empty_label.pack(expand=True)
            return

        # 按日期降序排列
        records.sort(key=lambda x: x.date, reverse=True)

        # 创建表格
        table_frame = tk.Frame(self.content_frame, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 创建 Treeview
        columns = ("date", "weight", "note")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        # 设置列标题
        tree.heading("date", text="日期")
        tree.heading("weight", text="体重 (kg)")
        tree.heading("note", text="备注")

        # 设置列宽
        tree.column("date", width=150, anchor=tk.CENTER)
        tree.column("weight", width=100, anchor=tk.CENTER)
        tree.column("note", width=250, anchor=tk.W)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        # 填充数据
        for record in records:
            date_str = record.date.strftime("%Y-%m-%d %H:%M")
            note = record.note or ""
            tree.insert("", tk.END, values=(date_str, f"{record.weight:.1f}", note))

        # 布局
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _show_chart_view(self) -> None:
        """显示图表视图。"""
        self._clear_content()

        # 标题
        title = tk.Label(
            self.content_frame,
            text="体重变化趋势",
            font=(self.font_family, 14, "bold"),
            bg="white",
        )
        title.pack(pady=10)

        # 获取数据
        records = self.store.get_all_records()

        if len(records) < 2:
            empty_label = tk.Label(
                self.content_frame,
                text="数据不足，需要至少2条记录才能显示图表",
                font=self.default_font,
                bg="white",
                fg="gray",
            )
            empty_label.pack(expand=True)
            return

        # 按日期排序
        records.sort(key=lambda x: x.date)

        # 导入 matplotlib
        try:
            import matplotlib
            matplotlib.use("TkAgg")
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            from matplotlib.figure import Figure

            # 设置中文字体
            plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
            plt.rcParams["axes.unicode_minus"] = False

        except ImportError:
            error_label = tk.Label(
                self.content_frame,
                text="请先安装 matplotlib: pip install matplotlib",
                font=self.default_font,
                bg="white",
                fg="red",
            )
            error_label.pack(expand=True)
            return

        # 创建图表
        self.fig = Figure(figsize=(6, 4), dpi=100)
        ax = self.fig.add_subplot(111)

        # 准备数据
        dates = [r.date for r in records]
        weights = [r.weight for r in records]

        # 绘制折线图
        ax.plot(dates, weights, "b-o", linewidth=2, markersize=4)  # type: ignore[arg-type]
        ax.fill_between(dates, weights, alpha=0.3)  # type: ignore[arg-type]

        # 设置图表属性
        ax.set_xlabel("日期", fontsize=10)
        ax.set_ylabel("体重 (kg)", fontsize=10)
        ax.set_title("体重变化趋势", fontsize=12, fontweight="bold")
        ax.grid(True, linestyle="--", alpha=0.7)

        # 自动旋转日期标签
        self.fig.autofmt_xdate()

        # 嵌入到 Tkinter
        canvas = FigureCanvasTkAgg(self.fig, master=self.content_frame)  # type: ignore[no-untyped-call]
        canvas.draw()  # type: ignore[no-untyped-call]
        canvas_widget = canvas.get_tk_widget()  # type: ignore[no-untyped-call]
        canvas_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.canvas_widget = canvas_widget

    def _show_add_view(self) -> None:
        """显示添加记录表单。"""
        self._clear_content()

        # 标题
        title = tk.Label(
            self.content_frame,
            text="添加体重记录",
            font=(self.font_family, 14, "bold"),
            bg="white",
        )
        title.pack(pady=20)

        # 表单框架
        form_frame = tk.Frame(self.content_frame, bg="white")
        form_frame.pack(expand=True)

        # 体重输入
        weight_frame = tk.Frame(form_frame, bg="white")
        weight_frame.pack(fill=tk.X, pady=10)

        weight_label = tk.Label(
            weight_frame,
            text="体重 (kg):",
            font=self.default_font,
            bg="white",
            width=12,
            anchor=tk.E,
        )
        weight_label.pack(side=tk.LEFT, padx=(0, 10))

        self.weight_var = tk.StringVar()
        weight_entry = tk.Entry(
            weight_frame,
            textvariable=self.weight_var,
            font=self.default_font,
            width=20,
        )
        weight_entry.pack(side=tk.LEFT)

        # 日期输入
        date_frame = tk.Frame(form_frame, bg="white")
        date_frame.pack(fill=tk.X, pady=10)

        date_label = tk.Label(
            date_frame,
            text="日期:",
            font=self.default_font,
            bg="white",
            width=12,
            anchor=tk.E,
        )
        date_label.pack(side=tk.LEFT, padx=(0, 10))

        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_entry = tk.Entry(
            date_frame,
            textvariable=self.date_var,
            font=self.default_font,
            width=20,
        )
        date_entry.pack(side=tk.LEFT)

        date_hint = tk.Label(
            date_frame,
            text="(格式: YYYY-MM-DD，留空默认今天)",
            font=(self.font_family, 9),
            bg="white",
            fg="gray",
        )
        date_hint.pack(side=tk.LEFT, padx=10)

        # 备注输入
        note_frame = tk.Frame(form_frame, bg="white")
        note_frame.pack(fill=tk.X, pady=10)

        note_label = tk.Label(
            note_frame,
            text="备注:",
            font=self.default_font,
            bg="white",
            width=12,
            anchor=tk.E,
        )
        note_label.pack(side=tk.LEFT, padx=(0, 10))

        self.note_var = tk.StringVar()
        note_entry = tk.Entry(
            note_frame,
            textvariable=self.note_var,
            font=self.default_font,
            width=30,
        )
        note_entry.pack(side=tk.LEFT)

        # 提交按钮
        submit_btn = tk.Button(
            form_frame,
            text="保存记录",
            font=self.button_font,
            command=self._save_record,
            bg="#4CAF50",
            fg="white",
            relief=tk.FLAT,
            padx=30,
            pady=8,
        )
        submit_btn.pack(pady=30)

    def _save_record(self) -> None:
        """保存体重记录。"""
        # 获取输入值
        weight_str = self.weight_var.get().strip()
        date_str = self.date_var.get().strip()
        note = self.note_var.get().strip() or None

        # 验证体重
        if not weight_str:
            messagebox.showerror("错误", "请输入体重")
            return

        try:
            weight = float(weight_str)
            if weight <= 30 or weight >= 300:
                messagebox.showerror("错误", "体重必须在 30-300 kg 之间")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
            return

        # 解析日期
        try:
            if date_str:
                record_date = datetime.strptime(date_str, "%Y-%m-%d")
            else:
                record_date = datetime.now()
        except ValueError:
            messagebox.showerror("错误", "日期格式不正确，请使用 YYYY-MM-DD")
            return

        # 创建并保存记录
        try:
            record = WeightRecord(date=record_date, weight=weight, note=note)
            self.store.save_record(record)
            messagebox.showinfo("成功", "体重记录已保存")

            # 清空输入框
            self.weight_var.set("")
            self.note_var.set("")
            self.date_var.set(datetime.now().strftime("%Y-%m-%d"))

        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")

    def run(self) -> None:
        """运行 GUI 程序。"""
        self.root.mainloop()


def main() -> None:
    """GUI 程序入口函数。"""
    app = WeightGUI()
    app.run()


if __name__ == "__main__":
    main()
