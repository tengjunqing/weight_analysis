"""报告生成测试。"""

import os
import shutil
import tempfile
from datetime import datetime, timedelta


from weight_analysis.data import DataStore
from weight_analysis.habit import HabitIntegrator
from weight_analysis.memory import MemoryEvent, MemoryManager
from weight_analysis.models import WeightRecord
from weight_analysis.report import ReportGenerator


class TestReportGenerator:
    """ReportGenerator 报告生成器测试类。"""

    def setup_method(self) -> None:
        """测试前准备。"""
        self.temp_dir = tempfile.mkdtemp()
        self.memory_file = os.path.join(self.temp_dir, "test_memory.json")
        self.data_file = os.path.join(self.temp_dir, "test_weight.json")

        self.memory_manager = MemoryManager(self.memory_file)
        self.data_store = DataStore(self.data_file)
        self.habit_integrator = HabitIntegrator(
            self.memory_manager, self.data_store
        )
        self.report_generator = ReportGenerator(
            self.data_store,
            self.memory_manager,
            self.habit_integrator,
        )

    def teardown_method(self) -> None:
        """测试后清理。"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def _add_weight_records(self, count: int = 10) -> None:
        """添加测试体重记录（最近N天）。"""
        now = datetime.now()
        for i in range(count):
            record = WeightRecord(
                date=now - timedelta(days=count - 1 - i),
                weight=75.0 - i * 0.1,
            )
            self.data_store.save_record(record)

    def _add_habit_events(self, days: int = 7) -> None:
        """添加测试习惯事件。"""
        now = datetime.now()
        event_types = ["exercise", "meal", "sleep"]
        for i in range(days):
            for j, event_type in enumerate(event_types):
                event = MemoryEvent(
                    event_type=event_type,
                    content=f"{event_type}事件{i}",
                    timestamp=now - timedelta(days=i, hours=j),
                )
                self.memory_manager.events.append(event)
        self.memory_manager._save_events()

    def test_generate_weekly_report_no_data(self) -> None:
        """测试无数据的周报生成。"""
        report = self.report_generator.generate_weekly_report()
        assert "# 体重分析周报" in report
        assert "暂无体重记录" in report
        assert "暂无习惯记录" in report

    def test_generate_weekly_report_with_data(self) -> None:
        """测试有数据的周报生成。"""
        self._add_weight_records(10)
        self._add_habit_events(7)
        report = self.report_generator.generate_weekly_report()

        # 验证报告结构
        assert "# 体重分析周报" in report
        assert "## 体重数据" in report
        assert "## 习惯执行" in report
        assert "## 本周建议" in report
        assert "报告由" in report

        # 验证数据内容
        assert "kg" in report
        assert "记录次数" in report
        assert "周变化" in report

    def test_generate_weekly_report_has_table(self) -> None:
        """测试周报包含表格。"""
        self._add_weight_records(10)
        report = self.report_generator.generate_weekly_report()
        assert "| 指标 | 数值 |" in report
        assert "|------|------|" in report

    def test_generate_weekly_report_daily_records(self) -> None:
        """测试周报包含每日记录明细。"""
        self._add_weight_records(10)
        report = self.report_generator.generate_weekly_report()
        assert "### 每日记录" in report
        assert "| 日期 | 体重 (kg) | 变化 |" in report

    def test_generate_monthly_report_no_data(self) -> None:
        """测试无数据的月报生成。"""
        report = self.report_generator.generate_monthly_report()
        assert "# 体重分析月报" in report
        assert "暂无体重记录" in report

    def test_generate_monthly_report_with_data(self) -> None:
        """测试有数据的月报生成。"""
        self._add_weight_records(30)
        self._add_habit_events(30)
        report = self.report_generator.generate_monthly_report()

        assert "# 体重分析月报" in report
        assert "## 月度体重统计" in report
        assert "## 长期行为模式" in report
        assert "## 月度建议" in report
        assert "月变化" in report
        assert "体重波动" in report

    def test_generate_monthly_report_weekly_trends(self) -> None:
        """测试月报包含周趋势。"""
        self._add_weight_records(30)
        report = self.report_generator.generate_monthly_report()
        # 如果有足够的数据，应该有周趋势
        if "### 周趋势" in report:
            assert "| 周起始 | 平均体重 | 变化 | 趋势 |" in report

    def test_generate_habit_report_no_data(self) -> None:
        """测试无数据的习惯报告。"""
        report = self.report_generator.generate_habit_report()
        assert "# 习惯分析报告" in report
        assert "## 习惯评分" in report
        assert "## 习惯与体重关联" in report
        assert "## 习惯改进建议" in report

    def test_generate_habit_report_with_data(self) -> None:
        """测试有数据的习惯报告。"""
        self._add_weight_records(10)
        self._add_habit_events(7)
        report = self.report_generator.generate_habit_report()

        assert "# 习惯分析报告" in report
        assert "## 习惯评分" in report
        assert "最近7天" in report
        assert "最近30天" in report
        assert "## 习惯改进建议" in report

    def test_generate_habit_report_has_scoring_table(self) -> None:
        """测试习惯报告包含评分表格。"""
        self._add_habit_events(7)
        report = self.report_generator.generate_habit_report()
        assert "| 周期 | 总分 | 等级 | 连续性 | 多样性 | 频率 |" in report

    def test_generate_progress_report_no_data(self) -> None:
        """测试无数据的进度报告。"""
        report = self.report_generator.generate_progress_report(70.0)
        assert "# 目标进度报告" in report
        assert "目标体重" in report
        assert "70.0" in report

    def test_generate_progress_report_with_data(self) -> None:
        """测试有数据的进度报告。"""
        self._add_weight_records(10)
        self._add_habit_events(5)
        report = self.report_generator.generate_progress_report(70.0)

        assert "# 目标进度报告" in report
        assert "## 进度概览" in report
        assert "## 趋势分析" in report
        assert "## 达标建议" in report
        assert "70.0" in report
        assert "起始体重" in report
        assert "当前体重" in report
        assert "完成度" in report

    def test_generate_progress_report_has_progress_bar(self) -> None:
        """测试进度报告包含进度条。"""
        self._add_weight_records(10)
        report = self.report_generator.generate_progress_report(70.0)
        assert "进度:" in report
        assert "#" in report  # 进度条字符

    def test_generate_progress_report_has_estimation(self) -> None:
        """测试进度报告包含预估完成日期。"""
        self._add_weight_records(10)
        report = self.report_generator.generate_progress_report(70.0)
        # 如果有足够的数据变化，应该有预估日期
        if "预估完成日期" in report:
            assert "天后" in report

    def test_reports_are_markdown_format(self) -> None:
        """测试所有报告都是 Markdown 格式。"""
        self._add_weight_records(10)
        self._add_habit_events(5)

        reports = [
            self.report_generator.generate_weekly_report(),
            self.report_generator.generate_monthly_report(),
            self.report_generator.generate_habit_report(),
            self.report_generator.generate_progress_report(70.0),
        ]

        for report in reports:
            # Markdown 标题
            assert report.startswith("#")
            # Markdown 分隔线
            assert "---" in report
            # Markdown 表格
            assert "|" in report
