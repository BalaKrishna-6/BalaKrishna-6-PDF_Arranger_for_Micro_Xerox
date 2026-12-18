# PDF Arranger for Micro Xerox — corrected A4 imposition version

## What this version fixes
The earlier version only reordered the original PDF pages. It relied on the printer's "Pages per sheet" setting to create the small boxes. This version actually places the selected number of original PDF pages onto each A4 side.

## Ratios
- 6:1, 7:1, 8:1, 9:1, and 10:1
- Three columns; rows are added as required.
- Each physical sheet uses `ratio` source pages on the front and `ratio` on the back.
- The 6:1 source-page ordering is preserved exactly:
  `1, 3, 5, 7, 9, 11, 8, 10, 12, 2, 4, 6`
- The same row-reversal rule is generalized to the other ratios.
- Every source page is used once; missing positions in a final incomplete sheet are left blank.

## Output
The output PDF contains actual A4 portrait pages:
1. front of sheet 1
2. back of sheet 1
3. front of sheet 2
4. back of sheet 2
...and so on.

## Printing
Because the output is already imposed, in the Xerox print dialog:
- Paper: A4
- Pages per sheet: **1**
- Two-sided / duplex: **On**
- Do not select 6-up, 8-up, 9-up, or 10-up again.
- Test one physical sheet first. Duplex flip edge depends on printer orientation.

## Run
Python 3.10+
```bash
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000`.

## Tests
```bash
pip install pytest
pytest -q
```
