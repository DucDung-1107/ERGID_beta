from docx import Document
import PyPDF2
def read_file_content(filepath):
    ext = os.path.splitext(filepath)[-1].lower()
    if ext == ".docx":
        try:
            doc = Document(filepath)
            return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        except Exception as e:
            return f"[LỖI đọc file Word: {e}]"
    elif ext == ".pdf":
        try:
            with open(filepath, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                return "\n".join(page.extract_text() or '' for page in reader.pages)
        except Exception as e:
            return f"[LỖI đọc file PDF: {e}]"
    else:
        return f"[Không hỗ trợ định dạng file: {ext}]"
import os
import requests
import sys

# Thêm thư mục cha vào sys.path để import utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import prompt_template

# Gemini API config
GEMINI_API_KEY = "AIzaSyClGHkAx5iEa2GwBHOHqCPnoQtgh_RNfUs"
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro:generateContent"


def generate_from_prompt(prompt_name: str, variables: dict) -> str:
    """
    Sinh nội dung từ prompt template và biến truyền vào, sử dụng Gemini 2.5 Pro API.
    """

    # Lấy template từ prompt_template.py
    if prompt_name == "contract_analysis_vi":
        template = prompt_template.contract_analysis_vi
    elif prompt_name == "contract_analysis_en":
        template = prompt_template.contract_analysis_en
    else:
        raise ValueError(f"Prompt template '{prompt_name}' not found.")

    # Render prompt với biến, tự động điền chuỗi rỗng cho biến thiếu
    import re
    class SafeDict(dict):
        def __missing__(self, key):
            return ""
    # Tìm tất cả biến trong template
    keys = set(re.findall(r'\{([\w_]+)\}', template))
    safe_vars = SafeDict(variables)
    for k in keys:
        if k not in safe_vars:
            safe_vars[k] = ""
    # Giới hạn độ dài nội dung hợp đồng gửi lên Gemini (ví dụ 6000 ký tự)
    MAX_CONTENT_LEN = 2000
    if "link_hop_dong" in safe_vars and len(safe_vars["link_hop_dong"]) > MAX_CONTENT_LEN:
        print(f"[CẢNH BÁO] Nội dung hợp đồng quá dài ({len(safe_vars['link_hop_dong'])} ký tự), sẽ tự động cắt ngắn khi gửi lên Gemini!")
        safe_vars["link_hop_dong"] = safe_vars["link_hop_dong"][:MAX_CONTENT_LEN] + "\n... [ĐÃ CẮT BỚT]"
    if "link_seed_tra_loi_mau" in safe_vars and len(safe_vars["link_seed_tra_loi_mau"]) > MAX_CONTENT_LEN:
        safe_vars["link_seed_tra_loi_mau"] = safe_vars["link_seed_tra_loi_mau"][:MAX_CONTENT_LEN] + "\n... [ĐÃ CẮT BỚT]"
    prompt = template.format(**safe_vars)

    # Gọi API Gemini
    headers = {"Content-Type": "application/json"}
    params = {"key": GEMINI_API_KEY}
    data = {
        "contents": [
            {"parts": [{"text": prompt}]}
        ]
    }

    try:
        response = requests.post(GEMINI_API_URL, headers=headers, params=params, json=data)
        if not response.ok:
            print(f"[LỖI Gemini] Status code: {response.status_code}")
            print(f"[LỖI Gemini] Response: {response.text}")
            return f"Lỗi Gemini API: {response.status_code} - {response.text}"
        result = response.json()
        output = result.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", None)
        if output and output.strip():
            return output.strip()
        else:
            print("\n[DEBUG] Prompt gửi lên Gemini:\n", prompt)
            print("\n[DEBUG] Response trả về từ Gemini:\n", result)
            # Nếu không có kết quả, thử lại với prompt đơn giản chỉ tóm tắt hợp đồng
            simple_prompt = f"Tóm tắt nội dung hợp đồng sau bằng tiếng Việt:\n{safe_vars['link_hop_dong']}"
            print("[DEBUG] Thử lại với prompt đơn giản...")
            data_simple = {"contents": [{"parts": [{"text": simple_prompt}]}]}
            response2 = requests.post(GEMINI_API_URL, headers=headers, params=params, json=data_simple)
            if not response2.ok:
                print(f"[LỖI Gemini - simple] Status code: {response2.status_code}")
                print(f"[LỖI Gemini - simple] Response: {response2.text}")
                return f"Lỗi Gemini API (simple): {response2.status_code} - {response2.text}"
            result2 = response2.json()
            output2 = result2.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", None)
            if output2 and output2.strip():
                return output2.strip()
            else:
                return "Không có kết quả từ Gemini (ngay cả với prompt đơn giản). Vui lòng kiểm tra lại dữ liệu đầu vào hoặc thử lại sau."
    except Exception as e:
        print("[LỖI Exception khi gọi Gemini]", e)
        return f"Lỗi Exception khi gọi Gemini: {e}"


def select_file(prompt_text, default_path=None):
    """
    Hàm chọn file, trả về đường dẫn tuyệt đối
    """
    if default_path:
        prompt = f"{prompt_text} (Enter để dùng mặc định: {default_path}): "
    else:
        prompt = f"{prompt_text}: "

    path = input(prompt).strip()
    if not path and default_path:
        path = default_path

    if not os.path.isfile(path):
        raise FileNotFoundError(f"Không tìm thấy file: {path}")

    return os.path.abspath(path)


if __name__ == "__main__":
    # Default paths (có thể thay đổi theo cấu trúc project của bạn)
    default_contract = r"C:\Users\Admin\Downloads\ERGID\data\contracts\Hopdong.docx"
    default_seed = r"C:\Users\Admin\Downloads\ERGID_beta\data\seed_data\Seed_Data_Response_Mau_With_Evidence.docx"



    link_hop_dong = select_file("Chọn file Hợp đồng cần phân tích", default_path=default_contract)
    print(f"Đã chọn Hợp đồng: {link_hop_dong}")
    content_hop_dong = read_file_content(link_hop_dong)

    link_seed_tra_loi_mau = select_file("Chọn file Seed Data Response mẫu", default_path=default_seed)
    print(f"Đã chọn Seed Data Response: {link_seed_tra_loi_mau}")
    content_seed_tra_loi_mau = read_file_content(link_seed_tra_loi_mau) if link_seed_tra_loi_mau else ""

    # Chuẩn bị biến cho prompt
    variables = {
        "link_hop_dong": content_hop_dong,
        "link_seed_tra_loi_mau": content_seed_tra_loi_mau
    }

    # Chọn ngôn ngữ: vi/en
    lang = input("Chọn ngôn ngữ (vi/en): ").strip().lower()
    prompt_key = "contract_analysis_en" if lang == "en" else "contract_analysis_vi"

    # Sinh response
    content = generate_from_prompt(prompt_key, variables)

    print("\n--- Kết quả phân tích hợp đồng ---\n")
    print(content)
