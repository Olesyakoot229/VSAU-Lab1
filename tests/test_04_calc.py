from input_tab import InputTab


def test_calc_cost_shows_result_in_label():
    tab = InputTab()
    tab.equipment.setCurrentText('Трактор')
    tab.area.setValue(1000)
    tab.calc_cost()
    assert '7000.00' in tab.cost_label.text()
