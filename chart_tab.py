from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QPushButton, QLabel)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from database import session, Record, EQUIPMENT


class ChartTab(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)

        flt = QHBoxLayout()
        self.f_equipment = QComboBox()
        self.f_equipment.addItem('Все')
        self.f_equipment.addItems(EQUIPMENT.keys())
        self.f_year = QComboBox()
        self._reload_years()
        btn = QPushButton('Показать диаграмму')
        btn.clicked.connect(self.draw)
        for w in (QLabel('Тип техники:'), self.f_equipment,
                  QLabel('Год:'), self.f_year, btn):
            flt.addWidget(w)
        lay.addLayout(flt)

        self._bars = []
        self._axes = ()
        self.figure = Figure(figsize=(8, 4.5))
        self.canvas = FigureCanvas(self.figure)
        lay.addWidget(self.canvas)

        self.canvas.mpl_connect('button_press_event', self.on_click)
        self.canvas.mpl_connect('motion_notify_event', self.on_move)

    def _reload_years(self):
        current = self.f_year.currentText()
        years = sorted({r.year for r in session.query(Record).all()})
        self.f_year.clear()
        self.f_year.addItem('Все')
        for y in years:
            self.f_year.addItem(str(y))
        i = self.f_year.findText(current)
        if i >= 0:
            self.f_year.setCurrentIndex(i)

    def draw(self):
        self._reload_years()
        q = session.query(Record)
        if self.f_equipment.currentText() != 'Все':
            q = q.filter(Record.equipment == self.f_equipment.currentText())
        if self.f_year.currentText() != 'Все':
            q = q.filter(Record.year == int(self.f_year.currentText()))
        rows = q.order_by(Record.id).all()

        types = ([self.f_equipment.currentText()] if self.f_equipment.currentText() != 'Все'
                 else list(EQUIPMENT.keys()))
        qty = {t: 0.0 for t in types}
        cost = {t: 0.0 for t in types}
        cnt = {t: 0 for t in types}
        for r in rows:
            if r.equipment in qty:
                qty[r.equipment] += r.quantity
                cost[r.equipment] += r.cost
                cnt[r.equipment] += 1

        self.figure.clear()
        self._bars = []
        ax1 = self.figure.add_subplot(121)
        ax2 = self.figure.add_subplot(122)
        self._axes = (ax1, ax2)

        specs = ((ax1, qty, 'Количество техники, ед.', 'tab:blue', 'Количество', 'ед.'),
                 (ax2, cost, 'Затраты на технику, руб.', 'tab:orange', 'Затраты', 'руб.'))
        for ax, data, ylabel, color, name, unit in specs:
            values = [data[t] for t in types]
            bars = ax.bar(range(len(types)), values, color=color, zorder=3)
            ax.set_xticks(range(len(types)))
            ax.set_xticklabels(types)
            ax.set_ylabel(ylabel)
            ax.set_title(f'{name} по видам техники')
            ax.grid(axis='y', alpha=0.3, zorder=0)
            ax.margins(y=0.15)
            for bar, t, v in zip(bars, types, values):
                ax.annotate(f'{v:.2f}', (bar.get_x() + bar.get_width() / 2, v),
                            ha='center', va='bottom', fontsize=8,
                            xytext=(0, 2), textcoords='offset points')
                self._bars.append((bar, f'{t}: {name.lower()} = {v:.2f} {unit} '
                                        f'(записей: {cnt[t]})'))
        if not rows:
            ax1.text(0.5, 0.5, 'Нет данных', transform=ax1.transAxes,
                     ha='center', va='center')
        self.figure.tight_layout()
        self.canvas.draw()

    def _info_under_cursor(self, event):
        if event.inaxes is None or event.inaxes not in self._axes:
            return None
        for bar, info in self._bars:
            if bar.axes is event.inaxes and bar.contains(event)[0]:
                return info
        return None

    def on_click(self, event):
        info = self._info_under_cursor(event)
        if info:
            self.window().setWindowTitle(info)

    def on_move(self, event):
        over = self._info_under_cursor(event) is not None
        self.canvas.setCursor(Qt.PointingHandCursor if over else Qt.ArrowCursor)
