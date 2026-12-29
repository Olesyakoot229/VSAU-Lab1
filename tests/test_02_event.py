from PyQt5.QtWidgets import QMessageBox, QPushButton
from input_tab import InputTab
import database


def test_click_calc_quantity_shows_warning(monkeypatch):
    warnings = []
    monkeypatch.setattr(QMessageBox, 'warning',
                        lambda *a, **kw: warnings.append(a))

    tab = InputTab()
    for btn in tab.findChildren(QPushButton):
        if 'Количество' in btn.text():
            btn.click()
            break

    assert len(warnings) == 1


def test_autosave_writes_record():
    tab = InputTab()
    tab.area.setValue(1000)
    tab.autosave()
    tab.autosave()
    assert len(database.session.query(database.Record).all()) == 1
