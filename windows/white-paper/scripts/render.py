"""Render a white paper JSON to a Letter PDF, then write a PNG of every page for visual QA.

Usage: render.py paper.json out.pdf [--pt 9.0] [--pages N]
  --pt     body font size in points (default 9.0; do not go below 8.5 to make text fit, cut words instead)
  --pages  expected page count; exits 1 if the PDF has a different count (title page counts as page 1)

paper.json:
{
  "label": "White paper",                         optional, small caps line above the title
  "title": "...", "subtitle": "...",
  "meta": [["Prepared by", "..."], ["Date", "..."]],   rows at the foot of the title page
  "pages": ["<html for page 2>", "<html for page 3>"]  each starts on a new page
}
Requires Google Chrome (or set CHROME to the path of chrome.exe) and pymupdf (pip install pymupdf)."""
import argparse, html, json, os, pathlib, subprocess, sys, tempfile


def find_chrome():
    """CHROME if it is set, otherwise Google Chrome where its installer puts it: for all users, or for one."""
    if os.environ.get('CHROME'):
        return os.environ['CHROME']
    roots = [os.environ.get(name) for name in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
    places = [pathlib.Path(root, 'Google', 'Chrome', 'Application', 'chrome.exe') for root in roots if root]
    return next((str(p) for p in places if p.exists()), None) or sys.exit('Google Chrome not found. Install it, or set CHROME to the path of chrome.exe.')


ap = argparse.ArgumentParser()
ap.add_argument('paper'); ap.add_argument('out')
ap.add_argument('--pt', type=float, default=9.0)
ap.add_argument('--pages', type=int)
a = ap.parse_args()

paper = json.loads(pathlib.Path(a.paper).read_text(encoding='utf-8-sig'))  # Windows would read it in its own code page
out = pathlib.Path(a.out).resolve()
pt = a.pt
e = html.escape

CSS = f"""
@page {{ size: Letter; margin: 0.6in 0.65in; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; background: #fff; color: #1b2430; }}
body {{ font-family: Charter, "Iowan Old Style", Georgia, serif; font-size: {pt}pt; line-height: 1.38; }}
h1, h2, h3, th, .meta, .label, small, .tag, .cell {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }}

/* title page */
.title-page {{ height: 9.75in; display: flex; flex-direction: column; justify-content: space-between; }}
.title-top {{ padding-top: 2.1in; }}
.label {{ font-size: 9pt; letter-spacing: .14em; text-transform: uppercase; color: #4a5a6e; margin: 0 0 14pt; }}
h1 {{ font-size: 28pt; line-height: 1.12; font-weight: 600; margin: 0 0 12pt; color: #0f2540; letter-spacing: -.01em; }}
.subtitle {{ font-size: 13.5pt; line-height: 1.35; color: #3b4a5c; margin: 0; max-width: 6.4in; }}
.rule {{ width: 1.1in; height: 3px; background: #0f2540; margin: 26pt 0 0; }}
.meta {{ font-size: 9.5pt; color: #3b4a5c; border-top: 1px solid #c9d1db; padding-top: 12pt; display: grid; grid-template-columns: 1.2in 1fr; row-gap: 4pt; margin: 0; }}
.meta dt {{ color: #6a7889; margin: 0; }}
.meta dd {{ margin: 0; color: #1b2430; }}

/* content pages */
.page {{ page-break-before: always; }}
.page h2 {{ font-size: 10.5pt; font-weight: 700; color: #0f2540; margin: 9pt 0 3pt; letter-spacing: .02em; }}
.page h2:first-child {{ margin-top: 0; }}
.page h3 {{ font-size: 9.5pt; font-weight: 700; color: #0f2540; margin: 7pt 0 2pt; }}
.page p {{ margin: 0 0 5pt; }}
.page p.sub {{ margin: 0 0 10pt; color: #3b4a5c; }}
.page ul {{ margin: 0 0 5pt; padding-left: 13pt; }}
.page li {{ margin: 0 0 2pt; }}
.page strong {{ color: #0f2540; }}
.page small {{ font-size: {pt - 2:.1f}pt; color: #5a6878; }}

/* data table: numbers per setup or option */
.page table.data {{ width: 100%; border-collapse: collapse; margin: 3pt 0 7pt; font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: {pt - 1.6:.1f}pt; line-height: 1.28; }}
.page table.data th {{ text-align: left; font-weight: 600; color: #0f2540; border-bottom: 1.2px solid #0f2540; padding: 2.5pt 5pt 2.5pt 0; vertical-align: bottom; }}
.page table.data td {{ border-bottom: .6px solid #d5dbe3; padding: 2.5pt 5pt 2.5pt 0; vertical-align: top; }}
.page table.data td.num, .page table.data th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.page table.data td.num {{ white-space: nowrap; }}

/* matrix: one row per item, one colored, labeled cell per setup */
.page table.matrix {{ width: 100%; border-collapse: collapse; }}
.page table.matrix th {{ font-size: {pt - 1:.1f}pt; font-weight: 600; color: #0f2540; text-align: left; padding: 0 6pt 4pt 0; vertical-align: bottom; }}
.page table.matrix thead th {{ border-bottom: 1.5px solid #0f2540; }}
.page table.matrix th.col {{ text-align: center; padding-right: 0; }}
.page table.matrix td {{ vertical-align: middle; }}
.page table.matrix td.item {{ border-bottom: .6px solid #d5dbe3; padding: 4.5pt 10pt 4.5pt 0; }}
.page table.matrix td.cell {{ text-align: center; white-space: nowrap; border: 2px solid #fff; border-top: 0; padding: 0 4pt;
  font-size: {pt - 1.2:.1f}pt; font-weight: 600; letter-spacing: .01em; }}
.page table.matrix td.bad {{ background: #c0392b; color: #fff; }}
.page table.matrix td.partial {{ background: #e8968d; color: #4a0f0b; }}
.page table.matrix td.good {{ background: #dcefdf; color: #1d5e2c; }}
.page table.matrix td.alt {{ background: #2f63b0; color: #fff; }}
.page table.matrix td.none {{ background: #eef1f4; color: #4a5a6e; }}
.page table.matrix tr.gap td {{ height: 9pt; padding: 0; border: 0; }}
.page .q {{ font-size: {pt + 0.2:.1f}pt; line-height: 1.3; color: #1b2430; }}
.page .tag {{ font-size: {pt - 2.2:.1f}pt; letter-spacing: .06em; text-transform: uppercase; color: #6a7889; margin-top: 2pt; }}
.page .tag b {{ font-weight: 700; color: #4a5a6e; margin-right: 7pt; }}
"""

meta = ''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in paper.get('meta', []))
label = f'<p class="label">{e(paper["label"])}</p>' if paper.get('label') else ''
pages = ''.join(f'<section class="page">{p}</section>' for p in paper.get('pages', []))
doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{e(paper['title'])}</title><style>{CSS}</style></head><body>
<section class="title-page">
  <div class="title-top">{label}<h1>{e(paper['title'])}</h1><p class="subtitle">{e(paper.get('subtitle', ''))}</p><div class="rule"></div></div>
  <dl class="meta">{meta}</dl>
</section>
{pages}
</body></html>"""

src = out.with_suffix('.html')
src.write_text(doc, encoding='utf-8')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:  # a profile of its own, so that a Chrome that is already open doesn't take the job over
    subprocess.run([find_chrome(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--run-all-compositor-stages-before-draw',
                    f'--user-data-dir={profile}', '--no-first-run', f'--print-to-pdf={out}', src.as_uri()], check=True, capture_output=True)

import pymupdf  # noqa: E402
pdf = pymupdf.open(out)
print('pages', pdf.page_count)
for i, page in enumerate(pdf):
    png = out.with_name(f'{out.stem}-p{i + 1}.png')
    page.get_pixmap(dpi=110).save(png)
    print(png)
if a.pages and pdf.page_count != a.pages:
    print(f'FAIL: expected {a.pages} pages, got {pdf.page_count}. Cut words before touching font size or margins.', file=sys.stderr)
    sys.exit(1)
