from input_tab import InputTab


def test_quantity_formula():
    tab = InputTab()
    tab.equipment.setCurrentText('Трактор')
    tab.area.setValue(1000)
    assert tab._quantity_value() == 2.0
