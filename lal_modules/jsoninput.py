"""
Load letter parameters from a single JSON file.

The JSON file is the single source of truth for a letter: senders, receivers,
cc, the article body and the output filename. Re-running the generator on an
edited JSON reproduces the PDF deterministically. See res/schema.json for the
expected shape and res/example.json for a filled-in sample.
"""
import json

def load_from_json(filepath):
    """Read and parse a letter JSON file. Returns a params dict, or None on error."""
    try:
        with open(filepath, 'r', encoding='utf-8') as json_file:
            data = json.load(json_file)
    except FileNotFoundError:
        print('找不到 JSON 檔案：' + filepath)
        return None
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        print('JSON 格式錯誤：' + str(error))
        return None
    return build_params(data)

def build_params(data):
    """Turn a parsed JSON dict into the keyword params core.generate_* expects.

    Pure function (no I/O) so it is straightforward to unit test.
    """
    text = data.get('article')
    if not text:
        print('JSON 缺少必要欄位 "article"（存證信函內文）。')
        return None

    senders, senders_addr = parties_to_lists(data.get('senders', []))
    receivers, receivers_addr = parties_to_lists(data.get('receivers', []))
    ccs, cc_addr = parties_to_lists(data.get('cc', []))

    return {
        'senders': senders,
        'senders_addr': senders_addr,
        'receivers': receivers,
        'receivers_addr': receivers_addr,
        'ccs': ccs,
        'cc_addr': cc_addr,
        'text': text,
        'output': data.get('output') or 'output.pdf',
    }

def parties_to_lists(parties):
    """Convert a JSON party list into the (names, addresses) pair core expects.

    Each party is {"name": "王 小明", "address": "..."}; the name is split on
    spaces into the list-of-parts representation used across lal_modules.core.
    """
    names = []
    addresses = []
    for party in parties:
        name = party.get('name', '')
        address = party.get('address', '')
        names.append(name.split(' '))
        addresses.append(address)
    return names, addresses
