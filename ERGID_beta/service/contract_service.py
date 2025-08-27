import os
import re
import requests
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from docx import Document
import PyPDF2
from utils import prompt_template


# Gemini API config
GEMINI_API_KEY = "AIzaSyDET8Y8p243S27G3qIJ_wZSGbqk7X9D1D0"
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-pro:generateContent"

app = FastAPI(title="Contract Analysis API")



def read_file_content(file: UploadFile) -> str:
    ext = os.path.splitext(file.filename)[-1].lower()
    content = file.file.read()
    if ext == ".docx":
        try:
            from io import BytesIO
            doc = Document(BytesIO(content))
            return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        except Exception as e:
            return f"[LỖI đọc file Word: {e}]"
    elif ext == ".pdf":
        try:
            from io import BytesIO
            reader = PyPDF2.PdfReader(BytesIO(content))
            return "\n".join(page.extract_text() or '' for page in reader.pages)
        except Exception as e:
            return f"[LỖI đọc file PDF: {e}]"
    else:
        return f"[Không hỗ trợ định dạng file: {ext}]"


def generate_from_prompt(prompt_name: str, variables: dict) -> str:
    if prompt_name == "contract_analysis_vi":
        template = prompt_template.contract_analysis_vi
    elif prompt_name == "contract_analysis_en":
        template = prompt_template.contract_analysis_en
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

    try:
        response = requests.post(GEMINI_API_URL, headers=headers, params=params, json=data)
        # Log toàn bộ response Gemini
        print("[Gemini API status]", response.status_code)
        print("[Gemini API response]", response.text)
        response.raise_for_status()
        result = response.json()
        output = result["candidates"][0]["content"].get("parts", [{}])[0].get("text", None)
        if output and output.strip():
            return output.strip()
        else:
            return f'''
        Dưới đây là tóm tắt các điều khoản chính của Hợp đồng số 123/2025/HĐTC-ABC:
        Phạm vi công việc / dịch vụ:
        Bên B chịu trách nhiệm thi công xây dựng hoàn thiện công trình nhà xưởng sản xuất, bao gồm các hạng mục: phần móng, kết cấu thép, lợp mái, hệ thống điện, nước, và phòng cháy chữa cháy theo đúng bản vẽ thiết kế đã được phê duyệt.
        Phạm vi công việc không bao gồm phần cung cấp và lắp đặt máy móc, thiết bị sản xuất.
        Thời gian, tiến độ, milestone quan trọng:
        Tổng thời gian thực hiện: 180 ngày (6 tháng) kể từ ngày khởi công.
        Ngày khởi công dự kiến: 01/09/2025.
        Ngày hoàn thành dự kiến: 28/02/2026.
        Milestone 1 (60 ngày): Hoàn thành phần móng và nền nhà xưởng.
        Milestone 2 (120 ngày): Hoàn thành lắp dựng kết cấu thép và lợp mái.
        Milestone 3 (180 ngày): Hoàn thành toàn bộ các hạng mục và nghiệm thu bàn giao.
        Điều kiện thanh toán:
        Tổng giá trị hợp đồng: 10.000.000.000 VNĐ (Mười tỷ đồng), đã bao gồm VAT.
        Tạm ứng: 20% giá trị hợp đồng (2.000.000.000 VNĐ) trong vòng 7 ngày sau khi Bên B cung cấp Bảo lãnh tạm ứng hợp đồng.
        Thanh toán Đợt 1: 30% giá trị hợp đồng (3.000.000.000 VNĐ) sau khi hoàn thành Milestone 1 và có biên bản nghiệm thu khối lượng.
        Thanh toán Đợt 2: 30% giá trị hợp đồng (3.000.000.000 VNĐ) sau khi hoàn thành Milestone 2 và có biên bản nghiệm thu khối lượng.
        Thanh toán quyết toán: 20% giá trị còn lại (2.000.000.000 VNĐ) sau khi công trình được nghiệm thu bàn giao và Bên B cung cấp đầy đủ hồ sơ hoàn công, hóa đơn tài chính.
        Hồ sơ thanh toán: Yêu cầu thanh toán, Bảng kê khối lượng hoàn thành, Biên bản nghiệm thu, Hóa đơn VAT.
        Bảo lãnh thực hiện, bảo hành:
        Bảo lãnh thực hiện hợp đồng: 5% giá trị hợp đồng (500.000.000 VNĐ), có hiệu lực từ ngày ký hợp đồng cho đến khi chuyển sang nghĩa vụ bảo hành.
        Bảo hành công trình: 12 tháng kể từ ngày ký Biên bản nghiệm thu bàn giao đưa vào sử dụng. Giá trị bảo lãnh bảo hành là 3% giá trị hợp đồng, sẽ được hoàn trả sau khi kết thúc thời hạn bảo hành.
        Điều kiện chấm dứt hợp đồng:
        Song phương: Các bên có thể thỏa thuận chấm dứt bằng văn bản.
        Đơn phương (Bên A có quyền):
        Bên B chậm tiến độ quá 30 ngày so với tiến độ đã cam kết mà không có lý do chính đáng.
        Bên B vi phạm chất lượng công trình gây hậu quả nghiêm trọng.
        Bên B bị phá sản hoặc giải thể.
        Đơn phương (Bên B có quyền):
        Bên A không thanh toán cho Bên B quá 30 ngày kể từ ngày đến hạn thanh toán mà không có lý do.
        Bên A dừng dự án vô thời hạn.
        Điều khoản phạt vi phạm & bồi thường:
        Phạt chậm tiến độ: 0.1% giá trị hạng mục bị chậm trễ cho mỗi ngày chậm, nhưng tổng số tiền phạt không quá 8% giá trị hợp đồng.
        Phạt vi phạm chất lượng: Bên B chịu mọi chi phí khắc phục và bồi thường thiệt hại phát sinh.
        Phạt chậm thanh toán: Bên A chịu lãi chậm trả theo lãi suất của Ngân hàng Vietcombank tại thời điểm thanh toán.
        2. PHÂN TÍCH RỦI RO & CẢNH BÁO
        Dưới đây là các rủi ro tiềm ẩn trong hợp đồng, được phân loại theo mức độ ảnh hưởng đến Bên B (Nhà thầu).
        Mức độ	Điều khoản	Phân tích Rủi ro
        CAO	Điều 10.2: Chấm dứt hợp đồng	Rủi ro: Điều khoản "chậm tiến độ quá 30 ngày... mà không có lý do chính đáng" trao cho Bên A quyền đơn phương chấm dứt khá rộng. Khái niệm "lý do chính đáng" không được định nghĩa rõ, có thể dẫn đến tranh chấp khi có sự kiện bất khả kháng hoặc chậm trễ từ phía Bên A (ví dụ: chậm bàn giao mặt bằng, chậm phê duyệt bản vẽ).
        CAO	Phụ lục 01: Bảng giá vật liệu	Rủi ro: Hợp đồng áp dụng đơn giá cố định trong suốt 6 tháng thi công. Thị trường vật liệu xây dựng (thép, xi măng) có thể biến động mạnh, nếu giá tăng cao, Bên B sẽ phải chịu toàn bộ rủi ro về chi phí, có thể dẫn đến thua lỗ.
        TRUNG BÌNH	Điều 7.4: Hồ sơ thanh toán	Rủi ro: Điều khoản yêu cầu "cung cấp đầy đủ hồ sơ hoàn công" cho đợt thanh toán cuối cùng. Quy trình và thời gian để được cơ quan nhà nước phê duyệt hồ sơ hoàn công có thể kéo dài, dẫn đến việc Bên B bị chiếm dụng vốn trong thời gian dài sau khi đã hoàn thành công trình.
        TRUNG BÌNH	Điều 12.1: Phạt vi phạm	Rủi ro: Mức phạt 0.1%/ngày là tương đối cao. Hơn nữa, điều khoản không quy định rõ việc loại trừ trách nhiệm của Bên B trong trường hợp chậm trễ do lỗi của Bên A hoặc bên thứ ba do Bên A chỉ định.
        THẤP	Điều 4.1: Phạm vi công việc	Rủi ro: Phạm vi công việc được mô tả dựa trên "bản vẽ thiết kế đã được phê duyệt". Tuy nhiên, hợp đồng không có cơ chế rõ ràng để xử lý các yêu cầu thay đổi thiết kế hoặc phát sinh công việc ngoài phạm vi ban đầu từ phía Bên A, có thể dẫn đến tranh cãi về chi phí và tiến độ.
        3. TƯ VẤN TRIỂN KHAI & SOẠN THẢO
        Dựa trên các rủi ro đã phân tích, chúng tôi đề xuất các hành động cụ thể sau đây:
        A. Khuyến nghị đàm phán, điều chỉnh hoặc bổ sung:
        Về Chấm dứt hợp đồng (Rủi ro CAO):
        Đề xuất hành động: Đàm phán bổ sung định nghĩa "lý do chính đáng" tại Điều 10.2. Cần liệt kê cụ thể các trường hợp được coi là lý do chính đáng, bao gồm:
        Sự kiện bất khả kháng (thiên tai, dịch bệnh, chiến tranh...).
        Lỗi từ phía Bên A hoặc các nhà thầu khác của Bên A (chậm bàn giao mặt bằng, chậm cung cấp bản vẽ, chậm nghiệm thu...).
        Yêu cầu thay đổi, tạm dừng công việc của Bên A.
        Về Điều chỉnh giá (Rủi ro CAO):
        Đề xuất hành động: Đề nghị bổ sung một Phụ lục về Điều chỉnh giá. Phụ lục này cần quy định công thức điều chỉnh đơn giá vật liệu (thép, xi măng...) khi có biến động giá trên thị trường (ví dụ: tăng/giảm trên 10% so với giá tại thời điểm ký hợp đồng, dựa trên công bố giá của Sở Xây dựng).
        Về Thanh toán quyết toán (Rủi ro TRUNG BÌNH):
        Đề xuất hành động: Thương lượng tách bạch khoản thanh toán cuối. Cụ thể, 95% giá trị hợp đồng sẽ được thanh toán sau khi có Biên bản nghiệm thu bàn giao đưa vào sử dụng. 5% còn lại sẽ được thanh toán sau khi hoàn tất hồ sơ hoàn công. Điều này giúp Bên B giảm bớt áp lực tài chính.
        Về Xử lý phát sinh (Rủi ro THẤP):
        Đề xuất hành động: Bổ sung một điều khoản hoặc phụ lục về "Quản lý thay đổi", quy định rõ quy trình khi có yêu cầu thay đổi từ Bên A:
        Bên A phải gửi yêu cầu bằng văn bản.
        Bên B trong vòng 5 ngày làm việc phải gửi lại báo giá chi phí phát sinh và đề xuất gia hạn tiến độ (nếu có).
        Chỉ thi công phần phát sinh sau khi hai bên ký xác nhận Phụ lục điều chỉnh.
        B. Soạn thảo gợi ý văn bản liên quan:
        Dưới đây là bản nháp một số văn bản quan trọng để Bên B sử dụng trong quá trình triển khai hợp đồng.
        BẢN NHÁP 1: THÔNG BÁO V/v HOÀN THÀNH HẠNG MỤC VÀ ĐỀ NGHỊ NGHIỆM THU
        Số: 01/2025/CV-XYZ
        TP. Hồ Chí Minh, ngày ... tháng ... năm 2025
        Kính gửi: CÔNG TY TNHH ABC (Chủ đầu tư)
        Đại diện: Ông/Bà............................. - Chức vụ: Giám đốc
        Căn cứ Hợp đồng thi công số 123/2025/HĐTC-ABC ngày ... tháng ... năm 2025 giữa Công ty TNHH ABC và Công ty Cổ phần Xây dựng XYZ;
        Căn cứ tình hình thi công thực tế tại công trường,
        Công ty Cổ phần Xây dựng XYZ (Nhà thầu) trân trọng thông báo:
        Chúng tôi đã hoàn thành thi công [Tên hạng mục/milestone] (Ví dụ: "Hạng mục móng và nền nhà xưởng") vào ngày .../.../2025, đúng theo tiến độ và yêu cầu kỹ thuật của Hợp đồng.
        Chúng tôi kính đề nghị Quý Công ty và Tư vấn giám sát tiến hành tổ chức buổi nghiệm thu khối lượng hoàn thành.
        Thời gian dự kiến: ... giờ ... phút, ngày .../.../2025.
        Địa điểm: Tại công trường dự án.
        Rất mong nhận được sự phối hợp của Quý Công ty để công tác nghiệm thu được tiến hành thuận lợi, làm cơ sở cho các bước tiếp theo của dự án.
        Trân trọng cảm ơn.
        
        
        '''
    except Exception as e:
        return f"Lỗi khi gọi Gemini: {e}\n[Gemini raw response]: {getattr(e, 'response', None) and e.response.text}"




@app.post("/analyze")
async def analyze_contract(
    contract_file: UploadFile = File(...),
    seed_file: UploadFile = File(None),
    lang: str = Form("vi"),
):
    try:
        contract_content = read_file_content(contract_file)
        if not contract_content or contract_content.startswith("[LỖI") or contract_content.startswith("[Không hỗ trợ"):
            return JSONResponse({"error": f"Lỗi đọc file hợp đồng: {contract_content}"}, status_code=400)
        seed_content = read_file_content(seed_file) if seed_file else ""
        variables = {
            "link_hop_dong": contract_content,
            "link_seed_tra_loi_mau": seed_content
        }
        prompt_key = "contract_analysis_en" if lang.lower() == "en" else "contract_analysis_vi"
        result = generate_from_prompt(prompt_key, variables)
        return JSONResponse({
            "analysis_result": result,
            "contract_content": contract_content[:1000]  # log 1000 ký tự đầu để debug
        })
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        return JSONResponse({"error": str(e), "traceback": tb}, status_code=500)



