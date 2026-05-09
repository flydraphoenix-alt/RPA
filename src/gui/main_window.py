import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QStackedWidget, QStatusBar, QLabel, QSplitter, QApplication
)
from PyQt5.QtCore import Qt

from src.actions.browser_actions import BrowserActions
from src.gui.element_picker import ElementPicker
from src.gui.flow_editor import FlowEditor
from src.gui.run_monitor import RunMonitor
from src.gui.log_viewer import LogViewer


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RPA 流程自动化系统")
        self.resize(1200, 800)

        self._browser_actions = BrowserActions(config={
            "headless": False,
            "timeout": 30000,
        })

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Horizontal)

        self.nav_list = QListWidget()
        self.nav_list.addItems(["元素拾取", "流程编辑器", "执行监控", "日志查看器"])
        self.nav_list.setFixedWidth(140)
        self.nav_list.currentRowChanged.connect(self._on_nav_changed)
        splitter.addWidget(self.nav_list)

        self.stack = QStackedWidget()
        self.element_picker = ElementPicker(browser_actions=self._browser_actions)
        self.flow_editor = FlowEditor()
        self.run_monitor = RunMonitor(browser_actions=self._browser_actions)
        self.log_viewer = LogViewer()
        self.stack.addWidget(self.element_picker)
        self.stack.addWidget(self.flow_editor)
        self.stack.addWidget(self.run_monitor)
        self.stack.addWidget(self.log_viewer)
        splitter.addWidget(self.stack)

        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        layout.addWidget(splitter)

        self.status_bar = QStatusBar()
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)
        self.setStatusBar(self.status_bar)

        self.nav_list.setCurrentRow(0)

    def _on_nav_changed(self, index):
        self.stack.setCurrentIndex(index)

    def show_element_picker(self):
        self.nav_list.setCurrentRow(0)

    def show_flow_editor(self):
        self.nav_list.setCurrentRow(1)

    def show_run_monitor(self):
        self.nav_list.setCurrentRow(2)

    def show_log_viewer(self):
        self.nav_list.setCurrentRow(3)

    def set_status(self, text):
        self.status_label.setText(text)


def run_gui():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    run_gui()
