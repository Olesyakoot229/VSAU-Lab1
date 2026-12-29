import sys

from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget
from input_tab import InputTab
from chart_tab import ChartTab

TITLE = 'Расчёт потребности в технике'


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(TITLE)
        self.resize(950, 650)
        self.tabs = QTabWidget()
        self.chart = ChartTab()
        self.tabs.addTab(InputTab(), 'Ввод данных')
        self.tabs.addTab(self.chart, 'Диаграмма')
        self.setCentralWidget(self.tabs)
        self.tabs.currentChanged.connect(self.on_tab_changed)

    def on_tab_changed(self, index):
        self.setWindowTitle(TITLE)
        if index == 1:
            self.chart._reload_years()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())
