
from math import ceil
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf._page import PageObject

SUPPORTED_RATIOS = (6, 7, 8, 9, 10)
COLUMNS = 3
A4_WIDTH = 595.2756
A4_HEIGHT = 841.8898
MARGIN = 18.0
GAP = 7.0

def page_order(total_pages: int, ratio: int = 6):
    """Return 0-based source indexes in the exact legacy 6:1-derived order."""
    if not isinstance(total_pages, int) or total_pages < 0:
        raise ValueError("total_pages must be a non-negative integer")
    if ratio not in SUPPORTED_RATIOS:
        raise ValueError(f"ratio must be one of {SUPPORTED_RATIOS}")
    rows = ceil(ratio / COLUMNS)
    front = [2 * i for i in range(ratio)]
    evens = [2 * i + 1 for i in range(ratio)]
    back = []
    for row in reversed(range(rows)):
        start = row * COLUMNS
        back.extend(evens[start:start + COLUMNS])
    pattern = front + back
    result = []
    for base in range(0, total_pages, 2 * ratio):
        count = min(2 * ratio, total_pages - base)
        result.extend(base + idx for idx in pattern if idx < count)
    return result

def _fit_page(target, source, x, y, cell_w, cell_h):
    src = source
    if src.rotation:
        src = src.clone()
        src.transfer_rotation_to_content()
    sw, sh = float(src.mediabox.width), float(src.mediabox.height)
    if sw <= 0 or sh <= 0:
        return
    scale = min(cell_w / sw, cell_h / sh)
    tx = x + (cell_w - sw * scale) / 2
    ty = y + (cell_h - sh * scale) / 2
    target.merge_transformed_page(src, Transformation().scale(scale).translate(tx, ty),
                                  over=True, expand=False)

def _side_page(reader, page_indexes, ratio):
    rows = ceil(ratio / COLUMNS)
    usable_w, usable_h = A4_WIDTH - 2 * MARGIN, A4_HEIGHT - 2 * MARGIN
    cell_w = (usable_w - (COLUMNS - 1) * GAP) / COLUMNS
    cell_h = (usable_h - (rows - 1) * GAP) / rows
    sheet = PageObject.create_blank_page(width=A4_WIDTH, height=A4_HEIGHT)
    for slot in range(ratio):
        if slot >= len(page_indexes):
            continue
        source_index = page_indexes[slot]
        row, col = divmod(slot, COLUMNS)
        x = MARGIN + col * (cell_w + GAP)
        y = A4_HEIGHT - MARGIN - (row + 1) * cell_h - row * GAP
        _fit_page(sheet, reader.pages[source_index], x, y, cell_w, cell_h)
    return sheet

def create_imposed_pdf(input_path, output_path, ratio):
    if ratio not in SUPPORTED_RATIOS:
        raise ValueError(f"ratio must be one of {SUPPORTED_RATIOS}")
    reader = PdfReader(input_path)
    if reader.is_encrypted and reader.decrypt("") == 0:
        raise ValueError("This PDF is password-protected. Remove its password and try again.")
    total = len(reader.pages)
    if total == 0:
        raise ValueError("The PDF contains no pages.")
    writer = PdfWriter()
    block_size = 2 * ratio
    for base in range(0, total, block_size):
        count = min(block_size, total - base)
        rows = ceil(ratio / COLUMNS)
        front_local = [2 * i for i in range(ratio)]
        even_grid = [2 * i + 1 for i in range(ratio)]
        back_local = []
        for row in reversed(range(rows)):
            start = row * COLUMNS
            back_local.extend(even_grid[start:start + COLUMNS])
        front_indexes = [base + idx for idx in front_local if idx < count]
        back_indexes = [base + idx for idx in back_local if idx < count]
        writer.add_page(_side_page(reader, front_indexes, ratio))
        writer.add_page(_side_page(reader, back_indexes, ratio))
    with open(output_path, "wb") as f:
        writer.write(f)
    return total, len(writer.pages)
