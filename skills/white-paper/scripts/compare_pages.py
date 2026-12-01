"""Compare two renders page by page, so a revision doesn't silently change pages the user already approved.
Usage: compare_pages.py old.pdf new.pdf
Prints, per page, whether the text is identical and the mean pixel difference (0.0 = identical)."""
import sys
import pymupdf

old, new = pymupdf.open(sys.argv[1]), pymupdf.open(sys.argv[2])
print(f'pages: old {old.page_count}, new {new.page_count}')
for i in range(max(old.page_count, new.page_count)):
    if i >= old.page_count or i >= new.page_count:
        print(f'page {i + 1}: only in {"new" if i >= old.page_count else "old"}')
        continue
    same_text = old[i].get_text() == new[i].get_text()
    a, b = old[i].get_pixmap(dpi=60), new[i].get_pixmap(dpi=60)
    if (a.width, a.height) == (b.width, b.height):
        diff = sum(abs(x - y) for x, y in zip(a.samples, b.samples)) / len(a.samples)
        print(f'page {i + 1}: text {"identical" if same_text else "CHANGED"}, pixel diff {diff:.2f}')
    else:
        print(f'page {i + 1}: text {"identical" if same_text else "CHANGED"}, size differs')
