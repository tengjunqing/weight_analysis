"""GUI 模块测试。"""

import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime

from weight_analysis.models import WeightRecord


@pytest.fixture
def mock_gui():
    """模拟 GUI 实例。"""
    with patch("weight_analysis.gui.tk") as mock_tk:
        # 模拟 Tk 根窗口
        root = MagicMock()
        mock_tk.Tk.return_value = root

        # 模拟 Frame
        mock_tk.Frame.return_value = MagicMock()

        # 模拟 Label
        mock_tk.Label.return_value = MagicMock()

        # 模拟 Button
        mock_tk.Button.return_value = MagicMock()

        # 模拟 StringVar
        string_var = MagicMock()
        string_var.get.return_value = ""
        mock_tk.StringVar.return_value = string_var

        # 模拟常量
        mock_tk.X = "x"
        mock_tk.Y = "y"
        mock_tk.BOTH = "both"
        mock_tk.LEFT = "left"
        mock_tk.RIGHT = "right"
        mock_tk.CENTER = "center"
        mock_tk.W = "w"
        mock_tk.E = "e"
        mock_tk.END = "end"
        mock_tk.GROOVE = "groove"
        mock_tk.FLAT = "flat"
        mock_tk.NORMAL = "normal"
        mock_tk.DISABLED = "disabled"

        with patch("weight_analysis.gui.ttk") as mock_ttk:
            # 模拟 Treeview
            tree = MagicMock()
            mock_ttk.Treeview.return_value = tree

            # 模拟 Scrollbar
            mock_ttk.Scrollbar.return_value = MagicMock()

            with patch("weight_analysis.gui.DataStore") as mock_store_class:
                store = MagicMock()
                store.get_all_records.return_value = []
                mock_store_class.return_value = store

                from weight_analysis.gui import WeightGUI
                gui = WeightGUI()

                yield gui, mock_tk, store


def test_gui_initialization(mock_gui):
    """测试 GUI 初始化。"""
    gui, mock_tk, store = mock_gui

    # 验证 Tk 被创建
    mock_tk.Tk.assert_called_once()

    # 验证标题设置
    gui.root.title.assert_called_once_with("体重分析智能体")
    gui.root.geometry.assert_called_once_with("800x600")


def test_gui_font_settings(mock_gui):
    """测试字体设置。"""
    gui, _, _ = mock_gui

    assert gui.font_family == "Microsoft YaHei"
    assert gui.default_font == ("Microsoft YaHei", 10)
    assert gui.title_font == ("Microsoft YaHei", 16, "bold")
    assert gui.button_font == ("Microsoft YaHei", 11)


def test_gui_data_store(mock_gui):
    """测试数据存储初始化。"""
    gui, _, store = mock_gui

    assert gui.store is not None


def test_show_data_view_empty(mock_gui):
    """测试空数据视图。"""
    gui, mock_tk, store = mock_gui

    # 设置空数据
    store.get_all_records.return_value = []

    # 调用方法
    gui._show_data_view()

    # 验证获取了数据
    store.get_all_records.assert_called()


def test_show_data_view_with_records(mock_gui):
    """测试有数据的数据视图。"""
    gui, mock_tk, store = mock_gui

    # 模拟记录
    records = [
        WeightRecord(
            date=datetime(2024, 1, 15),
            weight=75.5,
            note="运动后"
        ),
        WeightRecord(
            date=datetime(2024, 1, 16),
            weight=75.2,
            note=None
        ),
    ]
    store.get_all_records.return_value = records

    # 调用方法
    gui._show_data_view()

    # 验证获取了数据
    store.get_all_records.assert_called()


def test_show_chart_view_insufficient_data(mock_gui):
    """测试数据不足时的图表视图。"""
    gui, mock_tk, store = mock_gui

    # 设置数据不足
    store.get_all_records.return_value = [
        WeightRecord(date=datetime.now(), weight=75.0)
    ]

    # 调用方法
    gui._show_chart_view()

    # 验证获取了数据
    store.get_all_records.assert_called()


def test_show_add_view(mock_gui):
    """测试添加记录视图。"""
    gui, mock_tk, store = mock_gui

    # 调用方法
    gui._show_add_view()

    # 验证创建了表单组件
    assert mock_tk.Label.called or mock_tk.Frame.called


def test_save_record_empty_weight(mock_gui):
    """测试空体重输入。"""
    gui, mock_tk, store = mock_gui

    # 模拟空体重
    gui.weight_var = MagicMock()
    gui.weight_var.get.return_value = ""
    gui.date_var = MagicMock()
    gui.date_var.get.return_value = "2024-01-15"
    gui.note_var = MagicMock()
    gui.note_var.get.return_value = ""

    with patch("weight_analysis.gui.messagebox") as mock_msgbox:
        gui._save_record()
        mock_msgbox.showerror.assert_called_once_with("错误", "请输入体重")


def test_save_record_invalid_weight(mock_gui):
    """测试无效体重输入。"""
    gui, mock_tk, store = mock_gui

    # 模拟无效体重
    gui.weight_var = MagicMock()
    gui.weight_var.get.return_value = "abc"
    gui.date_var = MagicMock()
    gui.date_var.get.return_value = "2024-01-15"
    gui.note_var = MagicMock()
    gui.note_var.get.return_value = ""

    with patch("weight_analysis.gui.messagebox") as mock_msgbox:
        gui._save_record()
        mock_msgbox.showerror.assert_called_once_with("错误", "请输入有效的数字")


def test_save_record_weight_out_of_range(mock_gui):
    """测试超出范围的体重。"""
    gui, mock_tk, store = mock_gui

    # 模拟超出范围的体重
    gui.weight_var = MagicMock()
    gui.weight_var.get.return_value = "20"
    gui.date_var = MagicMock()
    gui.date_var.get.return_value = "2024-01-15"
    gui.note_var = MagicMock()
    gui.note_var.get.return_value = ""

    with patch("weight_analysis.gui.messagebox") as mock_msgbox:
        gui._save_record()
        mock_msgbox.showerror.assert_called_once_with(
            "错误", "体重必须在 30-300 kg 之间"
        )


def test_save_record_invalid_date(mock_gui):
    """测试无效日期输入。"""
    gui, mock_tk, store = mock_gui

    # 模拟无效日期
    gui.weight_var = MagicMock()
    gui.weight_var.get.return_value = "75.5"
    gui.date_var = MagicMock()
    gui.date_var.get.return_value = "invalid-date"
    gui.note_var = MagicMock()
    gui.note_var.get.return_value = ""

    with patch("weight_analysis.gui.messagebox") as mock_msgbox:
        gui._save_record()
        mock_msgbox.showerror.assert_called_once_with(
            "错误", "日期格式不正确，请使用 YYYY-MM-DD"
        )


def test_save_record_success(mock_gui):
    """测试成功保存记录。"""
    gui, mock_tk, store = mock_gui

    # 模拟有效输入
    gui.weight_var = MagicMock()
    gui.weight_var.get.return_value = "75.5"
    gui.date_var = MagicMock()
    gui.date_var.get.return_value = "2024-01-15"
    gui.note_var = MagicMock()
    gui.note_var.get.return_value = "运动后"

    with patch("weight_analysis.gui.messagebox") as mock_msgbox:
        gui._save_record()

        # 验证保存了记录
        store.save_record.assert_called_once()

        # 验证显示成功消息
        mock_msgbox.showinfo.assert_called_once_with("成功", "体重记录已保存")


def test_save_record_success_no_note(mock_gui):
    """测试成功保存记录（无备注）。"""
    gui, mock_tk, store = mock_gui

    # 模拟有效输入（无备注）
    gui.weight_var = MagicMock()
    gui.weight_var.get.return_value = "75.5"
    gui.date_var = MagicMock()
    gui.date_var.get.return_value = "2024-01-15"
    gui.note_var = MagicMock()
    gui.note_var.get.return_value = ""

    with patch("weight_analysis.gui.messagebox") as mock_msgbox:
        gui._save_record()

        # 验证保存了记录
        store.save_record.assert_called_once()

        # 验证显示成功消息
        mock_msgbox.showinfo.assert_called_once_with("成功", "体重记录已保存")


def test_main_function():
    """测试主函数。"""
    with patch("weight_analysis.gui.WeightGUI") as mock_gui_class:
        mock_gui = MagicMock()
        mock_gui_class.return_value = mock_gui

        from weight_analysis.gui import main
        main()

        mock_gui_class.assert_called_once()
        mock_gui.run.assert_called_once()
