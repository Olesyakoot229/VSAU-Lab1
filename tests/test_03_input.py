from PyQt5.QtWidgets import QMessageBox
from input_tab import InputTab
import database


def test_save_writes_record(monkeypatch):
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)
    tab = InputTab()
    tab.equipment.setCurrentText('Трактор')
    tab.year.setValue(2024)
    tab.area.setValue(1000)
    tab.save()
    records = database.session.query(database.Record).all()
    assert len(records) == 1
    assert records[0].equipment == 'Трактор'
    assert records[0].year == 2024
    assert records[0].quantity == 2.0
    assert records[0].cost == 7000
