from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTextEdit, QLabel, QProgressBar, QFileDialog,
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox, QMessageBox,
    QApplication
)
from PyQt5.QtCore import QTimer
from PyQt5.QtGui import QColor, QBrush
import asyncio


def _run_async(coro):
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


class RunMonitor(QWidget):
    def __init__(self, browser_actions=None):
        super().__init__()
        self._engine = None
        self._flow_path = None
        self._browser_actions = browser_actions

        layout = QVBoxLayout(self)

        top_bar = QHBoxLayout()
        top_bar.addWidget(QLabel("流程文件:"))
        self.flow_label = QLabel("未选择")
        self.flow_label.setStyleSheet("color: #569CD6;")
        top_bar.addWidget(self.flow_label)
        self.select_btn = QPushButton("选择流程")
        self.select_btn.clicked.connect(self._on_select_flow)
        top_bar.addWidget(self.select_btn)
        top_bar.addStretch()
        self.start_btn = QPushButton("▶ 启动")
        self.start_btn.clicked.connect(self._on_start)
        self.start_btn.setEnabled(False)
        top_bar.addWidget(self.start_btn)
        self.pause_btn = QPushButton("⏸ 暂停")
        self.pause_btn.clicked.connect(self._on_pause)
        self.pause_btn.setEnabled(False)
        top_bar.addWidget(self.pause_btn)
        self.stop_btn = QPushButton("⏹ 停止")
        self.stop_btn.clicked.connect(self._on_stop)
        self.stop_btn.setEnabled(False)
        top_bar.addWidget(self.stop_btn)
        layout.addLayout(top_bar)

        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.step_table = QTableWidget()
        self.step_table.setColumnCount(4)
        self.step_table.setHorizontalHeaderLabels(["步骤ID", "动作", "状态", "耗时"])
        self.step_table.horizontalHeader().setStretchLastSection(True)
        self.step_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.step_table.setEditTriggers(self.step_table.NoEditTriggers)
        self.step_table.setAlternatingRowColors(True)
        layout.addWidget(self.step_table)

        bottom_panel = QHBoxLayout()

        var_group = QGroupBox("变量")
        var_layout = QVBoxLayout(var_group)
        self.var_text = QTextEdit()
        self.var_text.setReadOnly(True)
        self.var_text.setMaximumHeight(150)
        self.var_text.setFont(QLabel().font())
        var_layout.addWidget(self.var_text)
        self.refresh_var_btn = QPushButton("刷新变量")
        self.refresh_var_btn.clicked.connect(self._on_refresh_vars)
        var_layout.addWidget(self.refresh_var_btn)
        bottom_panel.addWidget(var_group)

        log_group = QGroupBox("日志输出")
        log_layout = QVBoxLayout(log_group)
        log_btn_row = QHBoxLayout()
        self.copy_log_btn = QPushButton("复制")
        self.copy_log_btn.clicked.connect(self._on_copy_log)
        log_btn_row.addWidget(self.copy_log_btn)
        self.clear_log_btn = QPushButton("清除")
        self.clear_log_btn.clicked.connect(self._on_clear_log)
        log_btn_row.addWidget(self.clear_log_btn)
        log_btn_row.addStretch()
        log_layout.addLayout(log_btn_row)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(150)
        log_layout.addWidget(self.log_text)
        bottom_panel.addWidget(log_group)

        layout.addLayout(bottom_panel)

        self.status_label = QLabel("就绪，请选择流程文件")
        self.status_label.setStyleSheet("color: #999; padding: 4px;")
        layout.addWidget(self.status_label)

    def _on_select_flow(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择流程文件", "flows",
            "YAML Files (*.yaml *.yml);;All Files (*)"
        )
        if path:
            self._flow_path = path
            self.flow_label.setText(path)
            self.start_btn.setEnabled(True)
            self.status_label.setText(f"已选择: {path}")

    def _on_start(self):
        if self._flow_path is None:
            return
        self.start_btn.setEnabled(False)
        self.pause_btn.setEnabled(True)
        self.stop_btn.setEnabled(True)
        self.status_label.setText("正在执行...")
        self.progress.setVisible(True)
        self.progress.setRange(0, 0)
        self._log("流程开始执行")
        self.step_table.setRowCount(0)

        from src.core.flow_engine import FlowEngine
        from src.core.flow_parser import FlowParser

        self._engine = FlowEngine(config={"headless": False, "timeout": 30000})
        if self._browser_actions:
            self._engine._browser_actions = self._browser_actions
            self._engine._step_runner._browser_actions = self._browser_actions

        # Wire detailed step logging
        self._engine._step_runner.set_log_callback(self._on_step_log)

        try:
            result = _run_async(self._engine.run_flow(self._flow_path))
            if result.success:
                self.status_label.setText("执行完成")
                self._log("流程执行成功")
            else:
                self.status_label.setText(f"执行失败: {result.error}")
                self._log(f"流程执行失败: {result.error}")
        except Exception as e:
            self.status_label.setText(f"执行异常: {e}")
            self._log(f"执行异常: {e}")

        self.start_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)
        self.stop_btn.setEnabled(False)
        self.progress.setVisible(False)

    def _on_pause(self):
        self.pause_btn.setEnabled(False)
        self.start_btn.setEnabled(True)
        self.status_label.setText("已暂停")
        self.progress.setRange(0, 100)
        self._log("流程已暂停")

    def _on_stop(self):
        self.stop_btn.setEnabled(False)
        self.pause_btn.setEnabled(False)
        self.start_btn.setEnabled(True)
        self.status_label.setText("已停止")
        self.progress.setVisible(False)
        self._log("流程已停止")

    def _on_refresh_vars(self):
        if self._engine:
            vars_dict = self._engine.get_variables()
            lines = [f"{k}: {v}" for k, v in vars_dict.items()]
            self.var_text.setPlainText("\n".join(lines))

    def set_step_status(self, step_id: str, action: str,
                        status: str, duration: float = 0):
        row = self.step_table.rowCount()
        self.step_table.insertRow(row)
        self.step_table.setItem(row, 0, QTableWidgetItem(step_id))
        self.step_table.setItem(row, 1, QTableWidgetItem(action))
        status_item = QTableWidgetItem(status)
        if status == "成功":
            status_item.setForeground(QBrush(QColor("#4EC9B0")))
        elif status == "失败":
            status_item.setForeground(QBrush(QColor("#F44747")))
        self.step_table.setItem(row, 2, status_item)
        self.step_table.setItem(row, 3, QTableWidgetItem(f"{duration:.0f}ms"))
        self.step_table.scrollToBottom()

    def _log(self, message: str):
        self.log_text.append(message)
        self.log_text.ensureCursorVisible()

    def _on_copy_log(self):
        text = self.log_text.toPlainText()
        if text:
            QApplication.clipboard().setText(text)

    def _on_clear_log(self):
        self.log_text.clear()

    def _on_step_log(self, step_id: str, action: str, detail, status: str):
        """Callback from StepRunner for each step execution."""
        import datetime
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        detail_str = ""
        if isinstance(detail, dict):
            detail_str = ", ".join(f"{k}={v}" for k, v in list(detail.items())[:3])
        elif detail:
            detail_str = str(detail)[:80]

        self.set_step_status(step_id, action, status, 0)

        if status == "执行中":
            self._log(f"[{ts}] ▶ {action}")
            if step_id:
                self._log(f"         | step={step_id}")
        elif status == "成功":
            icon = "✅"
            self._log(f"[{ts}] {icon} {action} → 成功")
            if detail_str:
                self._log(f"         | 结果: {detail_str}")
        elif status == "失败":
            icon = "❌"
            self._log(f"[{ts}] {icon} {action} → 失败")
            if detail_str:
                self._log(f"         | 错误: {detail_str}")
