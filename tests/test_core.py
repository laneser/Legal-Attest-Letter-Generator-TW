"""Tests for lal_modules.core helpers, including the template-method skeleton."""
from lal_modules import core

class FakePainter:
    """Records draw calls so we can assert on core's layout logic without a PDF."""
    def __init__(self):
        self.strings = []
    def draw_string(self, x_begin, y_begin, text):
        self.strings.append((x_begin, y_begin, text))
    def draw_line(self, *args):
        pass
    def draw_rect(self, *args):
        pass
    def set_font(self, *args):
        pass
    def end_this_page(self):
        pass

def test_is_only_one_true_for_empty():
    assert core._is_only_one_name_or_address([], [])

def test_is_only_one_true_for_single():
    assert core._is_only_one_name_or_address([['a']], ['addr'])

def test_is_only_one_false_for_two_names():
    assert not core._is_only_one_name_or_address([['a'], ['b']], ['x', 'y'])

def test_is_only_one_false_for_two_addresses():
    assert not core._is_only_one_name_or_address([['a']], ['x', 'y'])

def test_reset_coordinates_and_counters():
    x_begin, y_begin, line, char = core._reset_coordinates_and_counters()
    assert (x_begin, y_begin) == core.CONTENT_X_Y_BEGIN
    assert line == 1
    assert char == 1

def test_get_new_line_resets_x_and_moves_down():
    new_x, new_y = core._get_new_line_coordinate(500)
    assert new_x == core.CONTENT_X_Y_BEGIN[0]
    assert new_y < 500

def test_fill_name_address_nonempty_draws_name_and_address():
    painter = FakePainter()
    out = core.fill_name_address(
        [['王', '大明']], ['台北市'],
        core._fill_info_if_empty, core._fill_info_if_nonempty,
        painter=painter, x_begin=0, y_begin=100)
    texts = [t for _, _, t in painter.strings]
    assert '姓名：王 大明' in texts
    assert '詳細地址：台北市' in texts
    assert out['y_begin'] < 100   # cursor advanced downward

def test_fill_name_address_empty_advances_and_returns_kwargs():
    # Regression: _fill_info_if_empty used to reference an undefined `painter`
    # and crash, and the skeleton discarded its advanced y_begin.
    painter = FakePainter()
    out = core.fill_name_address(
        [], [],
        core._fill_info_if_empty, core._fill_info_if_nonempty,
        painter=painter, x_begin=0, y_begin=100)
    assert out is not None
    assert out['y_begin'] < 100
    texts = [t for _, _, t in painter.strings]
    assert '姓名：' in texts
    assert '詳細地址：' in texts

def test_fill_name_address_pads_shorter_address_list():
    painter = FakePainter()
    core.fill_name_address(
        [['王', '大明'], ['陳', '小華']], ['只有一個地址'],
        core._fill_info_if_empty, core._fill_info_if_nonempty,
        painter=painter, x_begin=0, y_begin=100)
    texts = [t for _, _, t in painter.strings]
    assert '姓名：陳 小華' in texts
    assert '詳細地址：' in texts   # second party has no address -> blank
