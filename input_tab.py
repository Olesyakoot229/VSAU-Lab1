from datetime import date, datetime

from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QSpinBox,
                             QDoubleSpinBox, QCheckBox, QPushButton, QLabel, QMessageBox)
from database import session, Record, EQUIPMENT

AUTOSAVE_MS = 30000


class InputTab(QWidget):
    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        self._last_saved = None

        self.equipment = QComboBox()
        self.equipment.addItems(EQUIPMENT.keys())
        self.year = QSpinBox()
        self.year.setRange(2000, 2100)
        self.year.setValue(date.today().year)
        self.area = QDoubleSpinBox()
        self.area.setRange(0, 10000000)
        self.area.setDecimals(2)
        self.area.setSuffix(' га')
        self.load = QDoubleSpinBox()
        self.load.setRange(0.5, 1.0)
        self.load.setSingleStep(0.05)
        self.load.setDecimals(2)
        self.load.setValue(1.0)
        self.ref_label = QLabel()
        self.qty_label = QLabel('Количество техники: —')
        self.cost_label = QLabel('Затраты на технику: —')
        self.autosave_check = QCheckBox('Автосохранение каждые 30 секунд')
        self.autosave_check.setChecked(True)
        self.countdown_label = QLabel()
        self.status_label = QLabel('')

        for lbl, w in [('Тип техники:', self.equipment), ('Год:', self.year),
                       ('Площадь обработки:', self.area),
                       ('Коэффициент загрузки (0.5–1.0):', self.load)]:
            row = QHBoxLayout()
            row.addWidget(QLabel(lbl))
            row.addWidget(w)
            lay.addLayout(row)
        lay.addWidget(self.ref_label)

        b1 = QPushButton('Количество техники')
        b1.clicked.connect(self.calc_quantity)
        b2 = QPushButton('Затраты на технику')
        b2.clicked.connect(self.calc_cost)
        b3 = QPushButton('Сохранить в БД')
        b3.clicked.connect(self.save)
        for w in (b1, self.qty_label, b2, self.cost_label, b3, self.autosave_check,
                  self.countdown_label, self.status_label):
            lay.addWidget(w)
        lay.addStretch()

        self.equipment.currentIndexChanged.connect(self._reset)
        for w in (self.year, self.area, self.load):
            w.valueChanged.connect(self._reset)
        self.autosave_check.toggled.connect(self._toggle_autosave)
        self._reset()

        self.autosave_timer = QTimer(self)
        self.autosave_timer.setInterval(AUTOSAVE_MS)
        self.autosave_timer.timeout.connect(self.autosave)
        self.autosave_timer.start()
        self.tick_timer = QTimer(self)
        self.tick_timer.setInterval(1000)
        self.tick_timer.timeout.connect(self._update_countdown)
        self.tick_timer.start()
        self._update_countdown()

    def _ref(self):
        return EQUIPMENT[self.equipment.currentText()]

    def _reset(self, *_):
        norm, unit_cost = self._ref()
        self.ref_label.setText(f'Норма выработки: {norm} га; стоимость единицы: {unit_cost} руб.')
        self.qty_label.setText('Количество техники: —')
        self.cost_label.setText('Затраты на технику: —')
        self.status_label.setText('')

    def _quantity_value(self):
        if self.area.value() <= 0:
            return None
        return self.area.value() / self._ref()[0] * self.load.value()

    def _cost_value(self):
        quantity = self._quantity_value()
        if quantity is None:
            return None
        return quantity * self._ref()[1]

    def _signature(self):
        return (self.equipment.currentText(), self.year.value(),
                round(self.area.value(), 2), round(self.load.value(), 2))

    def calc_quantity(self):
        quantity = self._quantity_value()
        if quantity is None:
            QMessageBox.warning(self, 'Ошибка', 'Площадь обработки должна быть больше нуля')
        else:
            self.qty_label.setText(f'Количество техники: {quantity:.2f} ед.')

    def calc_cost(self):
        cost = self._cost_value()
        if cost is None:
            QMessageBox.warning(self, 'Ошибка', 'Площадь обработки должна быть больше нуля')
        else:
            self.qty_label.setText(f'Количество техники: {self._quantity_value():.2f} ед.')
            self.cost_label.setText(f'Затраты на технику: {cost:.2f} руб')

    def _store(self):
        session.add(Record(equipment=self.equipment.currentText(),
                           year=self.year.value(),
                           area=self.area.value(),
                           norm=self._ref()[0],
                           load=self.load.value(),
                           quantity=self._quantity_value(),
                           cost=self._cost_value()))
        session.commit()
        self._last_saved = self._signature()

    def save(self):
        if self._cost_value() is None:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля корректно')
            return
        if self._signature() == self._last_saved:
            self.status_label.setText('Эти данные уже сохранены в БД')
            return
        self._store()
        QMessageBox.information(self, 'Готово', 'Запись сохранена')

    def autosave(self):
        if not self.autosave_check.isChecked():
            return
        if self.area.value() <= 0:
            self.status_label.setText('Автосохранение пропущено: не указана площадь')
            return
        if self._signature() == self._last_saved:
            self.status_label.setText('Автосохранение: изменений нет')
            return
        self._store()
        self.status_label.setText(f'Автосохранение {datetime.now():%H:%M:%S}: запись сохранена')

    def _toggle_autosave(self, checked):
        if checked:
            self.autosave_timer.start()
        else:
            self.autosave_timer.stop()
        self._update_countdown()

    def _update_countdown(self):
        if self.autosave_timer.isActive():
            seconds = max(0, round(self.autosave_timer.remainingTime() / 1000))
            self.countdown_label.setText(f'До автосохранения: {seconds} с')
        else:
            self.countdown_label.setText('Автосохранение выключено')
