"""End-to-end smoke tests: JSON/params in, real PDF out.

These read res/tw_lal.pdf relative to the repo root, so pytest must run from
the repo root (it does by default). core writes its two temp files into the
current directory and clean_temp_files() removes them.
"""
import os
from pypdf import PdfReader
from lal_modules import core

def _page_count(path):
    return len(PdfReader(path).pages)

def _pages_are_distinct_objects(path):
    pages = PdfReader(path).pages
    idnums = [p.indirect_reference.idnum for p in pages]
    return len(set(idnums)) == len(idnums)

def test_generate_single_recipient_is_one_page(tmp_path):
    out = str(tmp_path / 'one.pdf')
    core.generate_text_and_letter(
        [['王', '大明']], ['台北市'],
        [['陳', '小華']], ['新北市'],
        [], [],
        '短內文一行')
    core.merge_text_and_letter(out)
    core.clean_temp_files()
    assert os.path.exists(out)
    assert _page_count(out) == 1

def test_generate_multi_recipient_empty_cc_regression(tmp_path):
    # Two receivers force the multi-page info-box path; an empty cc list used
    # to crash _fill_info_if_empty with a NameError. This must now succeed.
    out = str(tmp_path / 'multi.pdf')
    core.generate_text_and_letter(
        [['王', '大明']], ['台北市'],
        [['陳', '一'], ['林', '二']], ['新北市', '桃園市'],
        [], [],
        '短內文一行')
    core.merge_text_and_letter(out)
    core.clean_temp_files()
    assert os.path.exists(out)
    assert _page_count(out) >= 2   # content page(s) + appended info-box page
    assert _pages_are_distinct_objects(out)   # regression: pages were aliased

def test_generate_long_article_spans_multiple_pages(tmp_path):
    out = str(tmp_path / 'long.pdf')
    # Well past CONTENT_MAX_LINE_PER_PAGE lines -> forces a page break.
    article = '\n'.join('第%d行內容' % i for i in range(40))
    core.generate_text_and_letter(
        [['王', '大明']], ['台北市'],
        [['陳', '小華']], ['新北市'],
        [], [],
        article)
    core.merge_text_and_letter(out)
    core.clean_temp_files()
    assert os.path.exists(out)
    assert _page_count(out) >= 2
    assert _pages_are_distinct_objects(out)   # regression: pages were aliased
