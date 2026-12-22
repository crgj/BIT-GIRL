"""Bind the two full-resolution concept plates into a new edition of the workshop book."""
from pathlib import Path
import pymupdf as pdf
from PIL import Image
from hashlib import sha256
import json
D=Path(__file__).resolve().parent
room=D.parent/'地下核心组装车间'
original=D.parent/'设计规范'/'白翎-BL01-戰姬設計規範'/'原圖'
sources=[original/'白模網格.png',original/'彩色生成圖.png']
master=room/'繭室_地下核心组装车间.pdf'
edition=room/'繭室_設計手冊_白翎定稿版.pdf'
with pdf.open(master) as book, pdf.open(D/'cache/plates.pdf') as chapter:
    assert len(book)==9 and len(chapter)==2
    outline=book.get_toc()
    book.insert_pdf(chapter)
    book.set_toc(outline+[[1,'白翎  /  白模概念定稿',10],[1,'白翎  /  彩色生成圖',11]])
    book.set_metadata({**book.metadata,'title':'帝京理工  /  繭室設計手冊  /  白翎 BL-01 定稿版'})
    book.save(edition,deflate=True,garbage=3)
with pdf.open(edition) as book, pdf.open(master) as base:
    assert len(book)==11 and book.get_toc()[-1][-1]==11
    for i in range(len(base)):
        assert book[i].get_pixmap(matrix=pdf.Matrix(.25,.25)).digest==base[i].get_pixmap(matrix=pdf.Matrix(.25,.25)).digest
        assert len(book[i].get_links())==len(base[i].get_links())
    record={}
    for i,src in enumerate(sources,9):
        page=book[i]
        assert page.rect==base[0].rect
        ref=Image.open(src).convert('RGB')
        xref,=[a[0] for a in page.get_images() if a[2:4]==ref.size]
        assert pdf.Pixmap(book,xref).samples==ref.tobytes()
        record[src.name]={'page':i+1,'sha256':sha256(src.read_bytes()).hexdigest(),'rgb_identical':True}
    (D/'checks/plates.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
    print('All 9 pages preserved and 2 original RGB plates confirmed',edition)
