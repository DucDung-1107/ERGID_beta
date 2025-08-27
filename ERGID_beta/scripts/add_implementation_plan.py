import os
from docx import Document

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')

IMPLEMENTATION_PLAN = """
KẾ HOẠCH TRIỂN KHAI CHI TIẾT DỰ ÁN
1. Giai đoạn chuẩn bị: ...
2. Giai đoạn thực hiện: ...
3. Giai đoạn nghiệm thu & bàn giao: ...
4. Quản lý rủi ro và truyền thông: ...
(Điền chi tiết từng bước, mốc thời gian, trách nhiệm, sản phẩm bàn giao...)
"""

def add_plan_to_docx(docx_path):
    doc = Document(docx_path)
    doc.add_page_break()
    doc.add_heading("KẾ HOẠCH TRIỂN KHAI CHI TIẾT", level=1)
    for line in IMPLEMENTATION_PLAN.strip().split('\n'):
        doc.add_paragraph(line)
    doc.save(docx_path)

if __name__ == "__main__":
    for fname in os.listdir(DATA_DIR):
        if fname.lower().endswith('.docx'):
            fpath = os.path.join(DATA_DIR, fname)
            add_plan_to_docx(fpath)
            print(f"Đã cập nhật: {fname}")
