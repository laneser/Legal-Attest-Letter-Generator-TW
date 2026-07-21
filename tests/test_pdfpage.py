"""Tests for lal_modules.pdfpage over the modern pypdf API."""
import warnings

from pypdf import PdfReader
from lal_modules import pdfpage

TEMPLATE = 'res/tw_lal.pdf'

def test_pick_single_page(tmp_path):
    out = str(tmp_path / 'one.pdf')
    pick = pdfpage.PDFPagePick(TEMPLATE, out)
    pick.pick_individual_pages([0])
    pick.save()
    assert len(PdfReader(out).pages) == 1

def test_pick_same_page_twice_yields_independent_objects(tmp_path):
    # Regression: pypdf's PdfWriter caches clones by source-object identity,
    # so picking the same template page twice used to alias both output pages
    # onto one object. Downstream that made a multi-page letter stamp page 0's
    # content onto every page and drop the overflow. The two pages must be
    # distinct indirect objects.
    out = str(tmp_path / 'twice.pdf')
    pick = pdfpage.PDFPagePick(TEMPLATE, out)
    pick.pick_individual_pages([0])
    pick.pick_individual_pages([0])
    pick.save()
    reader = PdfReader(out)
    assert len(reader.pages) == 2
    assert (reader.pages[0].indirect_reference.idnum
            != reader.pages[1].indirect_reference.idnum)

def test_pick_invalid_page_is_skipped(tmp_path):
    out = str(tmp_path / 'none.pdf')
    pick = pdfpage.PDFPagePick(TEMPLATE, out)
    pick.pick_individual_pages([99])   # out of range -> skipped, not added
    pick.save()
    assert len(PdfReader(out).pages) == 0

def test_insert_blank_page_after_a_real_page(tmp_path):
    out = str(tmp_path / 'withblank.pdf')
    pick = pdfpage.PDFPagePick(TEMPLATE, out)
    pick.pick_individual_pages([0])
    pick.insert_blank_page()
    pick.save()
    assert len(PdfReader(out).pages) == 2

def test_merge_emits_no_deprecation_warning(tmp_path):
    # Regression for the pypdf deprecation behind the earlier aliasing bug:
    # merging a bare reader page (not attached to a writer) is deprecated and
    # documented as unreliable. This asserts the merge stays on the supported
    # path, independent of the global pytest filterwarnings setting.
    out = str(tmp_path / 'merged.pdf')
    merge = pdfpage.PDFPageMerge(TEMPLATE, TEMPLATE, out)
    with warnings.catch_warnings():
        warnings.simplefilter('error', DeprecationWarning)
        merge.merge_src_page_to_dest_page(0, 0)
        merge.save()
    assert len(PdfReader(out).pages) == 1

def test_merge_reports_src_page_count(tmp_path):
    # Build a 2-page source, then check PDFPageMerge sees both.
    src = str(tmp_path / 'src.pdf')
    pick = pdfpage.PDFPagePick(TEMPLATE, src)
    pick.pick_individual_pages([0])
    pick.pick_individual_pages([0])
    pick.save()
    merge = pdfpage.PDFPageMerge(src, TEMPLATE, str(tmp_path / 'm.pdf'))
    assert merge.get_src_total_page() == 2
