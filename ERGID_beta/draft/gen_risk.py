from docx import Document
import PyPDF2
import pandas as pd
import os, sys, requests, re

# Import utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils import prompt_template

# Gemini API config
GEMINI_API_KEY = "AIzaSyDnkv3Rk9A9tOKe3BYoarBfNdibALTiyWc"
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro:generateContent"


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
    elif ext == ".csv":
        try:
            df = pd.read_csv(filepath)
            return df.to_string(index=False)
        except Exception as e:
            return f"[LỖI đọc file CSV: {e}]"
    else:
        return f"[Không hỗ trợ định dạng file: {ext}]"


def generate_from_prompt(prompt_name: str, variables: dict) -> str:
    if prompt_name == "contract_analysis_vi":
        template = prompt_template.contract_analysis_vi
    elif prompt_name == "contract_analysis_en":
        template = prompt_template.contract_analysis_en
    elif prompt_name == "progress_risk_analysis_vi":
        template = prompt_template.progress_risk_analysis_vi
    else:
        raise ValueError(f"Prompt template '{prompt_name}' not found.")

    class SafeDict(dict):
        def __missing__(self, key):
            return ""
    keys = set(re.findall(r'\{([\w_]+)\}', template))
    safe_vars = SafeDict(variables)
    for k in keys:
        if k not in safe_vars:
            safe_vars[k] = ""
    prompt = template.format(**safe_vars)

    headers = {"Content-Type": "application/json"}
    params = {"key": GEMINI_API_KEY}
    data = {"contents": [{"parts": [{"text": prompt}]}]}

    response = requests.post(GEMINI_API_URL, headers=headers, params=params, json=data)
    response.raise_for_status()
    result = response.json()

    try:
        output = result["candidates"][0]["content"].get("parts", [{}])[0].get("text", None)
        if output and output.strip():
            return output.strip()
        else:
            return "Không có kết quả từ Gemini."
    except Exception as e:
        return f"Lỗi phân tích Gemini: {e}"


def select_file(prompt_text, default_path=None):
    path = input(f"{prompt_text} (Enter để dùng mặc định: {default_path}): ").strip()
    if not path and default_path:
        path = default_path
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Không tìm thấy file: {path}")
    return os.path.abspath(path)


if __name__ == "__main__":
    # Chọn file hợp đồng, seed, csv, ngôn ngữ
    hop_dong_path = input(f"Chọn file hợp đồng (Enter để bỏ qua): ").strip()
    seed_path = input(f"Chọn file Seed Data (Word mẫu công văn) (Enter để bỏ qua): ").strip()
    csv_path = input(f"Chọn file CSV tiến độ (Enter để bỏ qua): ").strip()
    lang = input("Chọn ngôn ngữ (vi/en): ").strip() or "vi"

    variables = {}
    if hop_dong_path:
        variables["link_hop_dong"] = read_file_content(hop_dong_path)
    if seed_path:
        variables["link_seed_tra_loi_mau"] = read_file_content(seed_path)
    if csv_path:
        variables["csv_tiendo"] = read_file_content(csv_path)

    if hop_dong_path:
        prompt_key = f"contract_analysis_{lang}"
    elif csv_path:
        prompt_key = "progress_risk_analysis_vi"
    else:
        print("Cần cung cấp hợp đồng hoặc file tiến độ!")
        exit(1)

    result = generate_from_prompt(prompt_key, variables)
    print("\n--- Kết quả phân tích ---\n")
    print(result)
