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
    except OSError as error:
        print('讀取 JSON 檔案失敗：' + str(error))
        return None
    return build_params(data)

def build_params(data):
    """Turn a parsed JSON dict into the keyword params core.generate_* expects.

    Pure function (no I/O) so it is straightforward to unit test. Returns None
    (with a printed message) rather than raising on structurally invalid input,
    since the JSON is typically produced by an assistant or by hand.
    """
    if not isinstance(data, dict):
        print('JSON 最外層必須是物件（{...}）。')
        return None

    text = data.get('article')
    if not text or not isinstance(text, str):
        print('JSON 缺少必要欄位 "article"（存證信函內文，需為字串）。')
        return None

    parsed = {}
    for key in ('senders', 'receivers', 'cc'):
        section = _parse_parties(data.get(key, []), key)
        if section is None:
            return None
        parsed[key] = section

    output = data.get('output')
    return {
        'senders': parsed['senders'][0],
        'senders_addr': parsed['senders'][1],
        'receivers': parsed['receivers'][0],
        'receivers_addr': parsed['receivers'][1],
        'ccs': parsed['cc'][0],
        'cc_addr': parsed['cc'][1],
        'text': text,
        'output': output if isinstance(output, str) and output else 'output.pdf',
    }

def _parse_parties(parties, section_name):
    """Validate one party section and delegate to parties_to_lists.

    Returns the (names, addresses) pair, or None (with a message) if the shape
    is invalid.
    """
    if not isinstance(parties, list):
        print('JSON 欄位 "%s" 必須是陣列。' % section_name)
        return None
    for party in parties:
        if not isinstance(party, dict):
            print('JSON 欄位 "%s" 的每個項目必須是物件（含 name／address）。' % section_name)
            return None
    return parties_to_lists(parties)

def parties_to_lists(parties):
    """Convert a JSON party list into the (names, addresses) pair core expects.

    Each party is {"name": "王 小明", "address": "..."}; the name is split on
    spaces into the list-of-parts representation used across lal_modules.core.
    Non-string name/address values are coerced to an empty string.
    """
    names = []
    addresses = []
    for party in parties:
        name = party.get('name', '')
        address = party.get('address', '')
        name = name if isinstance(name, str) else ''
        address = address if isinstance(address, str) else ''
        names.append(name.split(' '))
        addresses.append(address)
    return names, addresses
