"""Tests for lal_modules.jsoninput — the JSON single-source-of-truth loader."""
from lal_modules import jsoninput

def test_parties_to_lists_splits_name_on_space():
    names, addresses = jsoninput.parties_to_lists(
        [{'name': '王 大明', 'address': '台北市'}])
    assert names == [['王', '大明']]
    assert addresses == ['台北市']

def test_parties_to_lists_empty():
    assert jsoninput.parties_to_lists([]) == ([], [])

def test_parties_to_lists_missing_fields_default_to_blank():
    names, addresses = jsoninput.parties_to_lists([{}])
    assert names == [['']]        # ''.split(' ') == ['']
    assert addresses == ['']

def test_parties_to_lists_multiple_parties():
    names, addresses = jsoninput.parties_to_lists([
        {'name': '陳 一', 'address': '新北'},
        {'name': '林 二', 'address': '桃園'},
    ])
    assert names == [['陳', '一'], ['林', '二']]
    assert addresses == ['新北', '桃園']

def test_build_params_maps_all_sections():
    params = jsoninput.build_params({
        'senders': [{'name': '王 大明', 'address': 'A'}],
        'receivers': [{'name': '陳 小華', 'address': 'B'}],
        'cc': [{'name': '李 副本', 'address': 'C'}],
        'article': '內文',
        'output': 'out.pdf',
    })
    assert params['senders'] == [['王', '大明']]
    assert params['senders_addr'] == ['A']
    assert params['receivers'] == [['陳', '小華']]
    assert params['receivers_addr'] == ['B']
    assert params['ccs'] == [['李', '副本']]
    assert params['cc_addr'] == ['C']
    assert params['text'] == '內文'
    assert params['output'] == 'out.pdf'

def test_build_params_sections_default_to_empty():
    params = jsoninput.build_params({'article': 'x'})
    assert params['senders'] == []
    assert params['receivers'] == []
    assert params['ccs'] == []

def test_build_params_output_defaults_to_output_pdf():
    assert jsoninput.build_params({'article': 'x'})['output'] == 'output.pdf'

def test_build_params_missing_article_returns_none():
    assert jsoninput.build_params({'senders': []}) is None

def test_build_params_empty_article_returns_none():
    assert jsoninput.build_params({'article': ''}) is None

def test_load_from_json_file_not_found_returns_none():
    assert jsoninput.load_from_json('/no/such/file.json') is None

def test_load_from_json_invalid_json_returns_none(tmp_path):
    bad = tmp_path / 'bad.json'
    bad.write_text('{not valid json', encoding='utf-8')
    assert jsoninput.load_from_json(str(bad)) is None

def test_load_from_json_valid(tmp_path):
    good = tmp_path / 'ok.json'
    good.write_text('{"article": "hi", "senders": [{"name": "王 大明"}]}',
                    encoding='utf-8')
    params = jsoninput.load_from_json(str(good))
    assert params['text'] == 'hi'
    assert params['senders'] == [['王', '大明']]
    assert params['senders_addr'] == ['']   # address omitted -> blank
