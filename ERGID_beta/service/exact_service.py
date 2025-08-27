import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import shutil
import os
import pandas as pd
import matplotlib.pyplot as plt
import re
import io
import base64
from datetime import datetime
from draft.contract_exact import process_contract_word_url
'''
Gửi file Word (hoặc URL) lên endpoint /extract-gantt
API sẽ extract ra CSV, lưu vào database, trả về:
Đường dẫn file CSV
Đường dẫn bản lưu database
Ảnh Gantt chart (dạng base64, frontend chỉ cần render)
Preview 5 dòng đầu của file CSV
'''
app = FastAPI()

DATA_FOLDER = "data"
DATABASE_FOLDER = "database"
os.makedirs(DATA_FOLDER, exist_ok=True)
os.makedirs(DATABASE_FOLDER, exist_ok=True)

def parse_dates_with_default_year(date_str, default_year=None):
    if default_year is None:
        default_year = datetime.now().year
    if isinstance(date_str, str) and re.match(r"^\d{1,2}/\d{1,2}$", date_str.strip()):
        return f"{date_str.strip()}/{default_year}"
    return date_str

def plot_gantt_base64(df):
    df_ = df.copy()
    df_.sort_values("start_day", inplace=True)
    y_pos = range(len(df_))
    fig, ax = plt.subplots(figsize=(10, 4 + len(df_) * 0.3))
    ax.barh(
        y=list(y_pos),
        width=(df_["end_day"] - df_["start_day"]).dt.days + 1,
        left=df_["start_day"].map(pd.Timestamp.to_pydatetime),
        height=0.45,
        color="skyblue",
        edgecolor="black"
    )
    progress_numeric = pd.to_numeric(df_["progress"], errors="coerce").fillna(0)
    progress_width_days = ((df_["end_day"] - df_["start_day"]).dt.days + 1) * (progress_numeric / 100.0)
    ax.barh(
        y=list(y_pos),
        width=progress_width_days,
        left=df_["start_day"].map(pd.Timestamp.to_pydatetime),
        height=0.2,
        color="green"
    )
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(df_["Task"])
    ax.invert_yaxis()
    from matplotlib.dates import DateFormatter, AutoDateLocator
    locator = AutoDateLocator()
    formatter = DateFormatter("%Y-%m-%d")
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(formatter)
    fig.autofmt_xdate()
    ax.set_xlabel("Date")
    ax.set_title("Project Gantt Chart")
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode("utf-8")
    return img_base64

@app.post("/extract-gantt")
async def extract_and_gantt(
    contract_file: UploadFile = File(None),
    contract_url: str = Form(None),
    save_to_db: bool = Form(True)
):
    # Xác định nguồn file: upload hay url
    if contract_file:
        temp_path = os.path.join(DATA_FOLDER, f"temp_{contract_file.filename}")
        with open(temp_path, "wb") as f:
            f.write(await contract_file.read())
        input_path = temp_path
    elif contract_url:
        input_path = contract_url
    else:
        return JSONResponse({"error": "Phải upload file hoặc nhập URL."}, status_code=400)
    try:
        csv_path, db_path = process_contract_word_url(input_path)
        # Đọc csv ra dataframe
        df = pd.read_csv(csv_path)
        df["start_day"] = df["start_day"].apply(parse_dates_with_default_year)
        df["end_day"] = df["end_day"].apply(parse_dates_with_default_year)
        df["start_day"] = pd.to_datetime(df["start_day"], format='%d/%m/%Y', errors='coerce')
        df["end_day"] = pd.to_datetime(df["end_day"], format='%d/%m/%Y', errors='coerce')
        df["Duration"] = (df["end_day"] - df["start_day"]).dt.days + 1
        # Vẽ gantt chart trả về base64
        gantt_base64 = plot_gantt_base64(df)
        # Lưu vào database nếu cần
        if save_to_db:
            db_csv_path = os.path.join(DATABASE_FOLDER, os.path.basename(csv_path))
            shutil.copy(csv_path, db_csv_path)
        # Xóa file tạm nếu có
        if contract_file and os.path.exists(temp_path):
            os.remove(temp_path)
        # Trả về thông tin csv, db, ảnh gantt, và preview 5 dòng đầu
        return JSONResponse({
            "csv_path": csv_path,
            "db_path": db_path,
            "gantt_chart_base64": gantt_base64,
            "preview": df.head(5).to_dict(orient="records")
        })
    except Exception as e:
        if contract_file and os.path.exists(temp_path):
            os.remove(temp_path)
        return JSONResponse({"error": str(e)}, status_code=500)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("service.exact_service:app", host="0.0.0.0", port=8001, reload=True)
