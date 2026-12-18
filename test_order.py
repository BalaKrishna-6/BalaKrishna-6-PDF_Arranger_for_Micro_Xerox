
import pytest
from layout import page_order, create_imposed_pdf
from pypdf import PdfReader, PdfWriter

def one_based(order): return [x+1 for x in order]

def test_original_six_to_one_pattern_is_unchanged():
    assert one_based(page_order(12,6)) == [1,3,5,7,9,11,8,10,12,2,4,6]

def test_nine_to_one_order_uses_reversed_back_rows():
    assert one_based(page_order(18,9)) == [1,3,5,7,9,11,13,15,17,14,16,18,8,10,12,2,4,6]

@pytest.mark.parametrize("ratio",[6,7,8,9,10])
def test_all_pages_used_once(ratio):
    for total in range(0, 3*ratio*2+1):
        order=page_order(total,ratio)
        assert sorted(order)==list(range(total))
        assert len(order)==total

def test_output_is_real_a4_imposition(tmp_path):
    src=tmp_path/"source.pdf"; out=tmp_path/"out.pdf"
    w=PdfWriter()
    for _ in range(18): w.add_blank_page(width=300,height=400)
    with open(src,"wb") as f: w.write(f)
    total,sides=create_imposed_pdf(str(src),str(out),9)
    r=PdfReader(str(out))
    assert total==18 and sides==2 and len(r.pages)==2
    assert abs(float(r.pages[0].mediabox.width)-595.2756)<1
    assert abs(float(r.pages[0].mediabox.height)-841.8898)<1

def test_partial_block_produces_blank_slots_not_lost_pages(tmp_path):
    src=tmp_path/"source.pdf"; out=tmp_path/"out.pdf"
    w=PdfWriter()
    for _ in range(10): w.add_blank_page(width=300,height=400)
    with open(src,"wb") as f: w.write(f)
    total,sides=create_imposed_pdf(str(src),str(out),6)
    assert total==10 and sides==2
    assert len(PdfReader(str(out)).pages)==2
