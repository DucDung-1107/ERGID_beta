contract_analysis_vi = """
Bạn là chuyên gia pháp lý và quản lý dự án. 
Dựa trên mẫu công văn dưới đây:

[MẪU CÔNG VĂN]
{seed_doc}

Và dữ liệu tiến độ dự án trong bảng sau (từ file CSV):

[BẢNG TIẾN ĐỘ]
{csv_data}

Hãy lập một công văn chính thức bằng tiếng Việt, giữ nguyên format mẫu, nhưng cập nhật nội dung dựa trên dữ liệu tiến độ ở bảng CSV. 
Đặc biệt cần:
- Liệt kê đầy đủ các task, thời gian bắt đầu, kết thúc, tiến độ, và người phụ trách.
- Phân tích các rủi ro tiềm ẩn (ví dụ: task trễ, tiến độ thấp, phụ thuộc nhiều vào một cá nhân).
- Đề xuất biện pháp xử lý.

Đầu ra: Văn bản công văn hoàn chỉnh, giữ văn phong hành chính.
"""

contract_analysis_en = """
You are a legal and project management expert.
Based on the following official document template:

[OFFICIAL LETTER TEMPLATE]
{seed_doc}

And the project schedule data from the CSV file:

[PROJECT SCHEDULE]
{csv_data}

Please generate a formal official letter in English, keeping the same structure as the template, but updated with the schedule data.  
Make sure to:
- List all tasks with start date, end date, progress, and owner.
- Analyze potential risks (e.g., delayed tasks, low progress, over-dependency on one person).
- Provide mitigation measures.

Output: A complete official letter in professional administrative style.
"""
 
__all__ = [
   "contract_analysis_vi",
   "contract_analysis_en"
]
