import requests
import os
import csv
from datetime import datetime
from docx import Document
import re, json
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import pandas as pd
from draft.gen_risk import read_file_content, generate_from_prompt

GEMINI_API_KEY = "AIzaSyB4X5WJ6Nd46CM_UvzKPgpynJM2E91p3rg"
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-002:generateContent"

DATA_FOLDER = "data"
DATABASE_FOLDER = "database"
os.makedirs(DATA_FOLDER, exist_ok=True)
os.makedirs(DATABASE_FOLDER, exist_ok=True)

app = FastAPI()


def download_docx_from_url(url, save_path):
    response = requests.get(url)
    if response.status_code == 200:
        with open(save_path, "wb") as f:
            f.write(response.content)
        return save_path
    else:
        raise Exception("Failed to download file.")


def extract_text_from_docx(docx_path):
    doc = Document(docx_path)
    return "\n".join([para.text for para in doc.paragraphs if para.text.strip()])


def gemini_extract_tasks(text):
    prompt = (
        "Extract all tasks from the following contract text. "
        "For each task, provide: Task, start day, end day, progress (as percent or 'unknown'), owner. "
        "Return as a JSON list of objects with keys: Task, start_day, end_day, progress, owner.\n\n"
        f"Contract text:\n{text}"
    )
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    params = {"key": GEMINI_API_KEY}
    response = requests.post(GEMINI_API_URL, headers=headers, params=params, json=payload)
    try:
        response.raise_for_status()
    except requests.HTTPError as e:
        print("Gemini API error:", response.status_code, response.text)
        raise
    candidates = response.json().get("candidates", [])
    if not candidates:
        raise Exception("No response from Gemini API.")
    # Find the first JSON array in the response
    match = re.search(r'\[.*\]', candidates[0]["content"]["parts"][0]["text"], re.DOTALL)
    if match:
        return json.loads(match.group(0))
    else:
        raise Exception("Could not parse Gemini response.")


def save_tasks_to_csv(tasks, base_filename):
    csv_path = os.path.join(DATA_FOLDER, base_filename + ".csv")
    db_path = os.path.join(DATABASE_FOLDER, base_filename + ".csv")
    fieldnames = ["Task", "start_day", "end_day", "progress", "owner"]
    with open(csv_path, "w", newline='', encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for task in tasks:
            writer.writerow(task)
    # Copy to database folder
    with open(db_path, "w", newline='', encoding="utf-8") as f_db:
        writer = csv.DictWriter(f_db, fieldnames=fieldnames)
        writer.writeheader()
        for task in tasks:
            writer.writerow(task)
    return csv_path, db_path


def process_contract_word_url(word_url):
    filename = os.path.basename(word_url).split("?")[0]
    base_filename = os.path.splitext(filename)[0] + "_" + datetime.now().strftime("%Y%m%d%H%M%S")
    docx_path = os.path.join(DATA_FOLDER, base_filename + ".docx")
    download_docx_from_url(word_url, docx_path)
    text = extract_text_from_docx(docx_path)
    tasks = gemini_extract_tasks(text)
    return save_tasks_to_csv(tasks, base_filename)


@app.post("/analyze-risk")
async def analyze_risk(
    csv_file: UploadFile = File(...)
):
    try:
        # Lưu file tạm
        temp_path = f"temp_{csv_file.filename}"
        with open(temp_path, "wb") as f:
            f.write(await csv_file.read())
        # Đọc nội dung CSV
        csv_content = read_file_content(temp_path)
        variables = {"csv_tiendo": csv_content}
        result = generate_from_prompt("progress_risk_analysis_vi", variables)
        os.remove(temp_path)
        return JSONResponse({"result": result})
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return JSONResponse({"error": str(e)}, status_code=500)


# Example usage:
import os


def is_url(path):
    return path.startswith("http://") or path.startswith("https://")


def download_docx_from_url(url, save_path):
    if is_url(url):
        import requests
        response = requests.get(url)
        with open(save_path, "wb") as f:
            f.write(response.content)
    else:
        # Nếu là file local thì copy
        import shutil
        shutil.copy(url, save_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("service.riskgen_service:app", host="0.0.0.0", port=8002, reload=True)

