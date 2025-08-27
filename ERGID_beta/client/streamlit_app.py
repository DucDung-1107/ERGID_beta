import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import base64

# Định nghĩa URL cho từng backend service (cổng thực tế)
CONTRACT_API_URL = "http://localhost:8003"  # contract_service.py
GANTT_API_URL = "http://localhost:8004"      # exact_service.py
RISK_API_URL = "http://localhost:8006"       # riskgen_service.py

st.set_page_config(page_title="ERGID Dashboard", layout="wide")

def get_sample_dashboard():
    data1 = pd.DataFrame({
        "Task": ["Khởi động", "Thiết kế", "Triển khai", "Nghiệm thu"],
        "start_day": ["01/08/2025", "05/08/2025", "15/08/2025", "25/08/2025"],
        "end_day":   ["04/08/2025", "14/08/2025", "24/08/2025", "28/08/2025"],
        "progress": [100, 80, 40, 0],
        "owner": ["A", "B", "C", "D"]
    })
    data2 = pd.DataFrame({
        "Task": ["Chuẩn bị", "Phát triển", "Kiểm thử", "Bàn giao"],
        "start_day": ["02/08/2025", "06/08/2025", "18/08/2025", "27/08/2025"],
        "end_day":   ["05/08/2025", "17/08/2025", "26/08/2025", "30/08/2025"],
        "progress": [100, 60, 0, 0],
        "owner": ["E", "F", "G", "H"]
    })
    return [
        {
            "name": "Dự án mẫu 1",
            "start_date": data1["start_day"].min(),
            "end_date": data1["end_day"].max(),
            "tasks": data1.to_dict(orient="records"),
            "df": data1
        },
        {
            "name": "Dự án mẫu 2",
            "start_date": data2["start_day"].min(),
            "end_date": data2["end_day"].max(),
            "tasks": data2.to_dict(orient="records"),
            "df": data2
        }
    ]

def load_dashboard():
    if 'dashboard' not in st.session_state:
        st.session_state['dashboard'] = get_sample_dashboard()
    return st.session_state['dashboard']

def save_dashboard(dashboard):
    st.session_state['dashboard'] = dashboard

def dashboard_tab():
    st.header("📊 Dashboard Dự Án Tổng Hợp")
    dashboard = load_dashboard()

    # Upload file CSV để thêm dự án mới
    st.subheader("Thêm dự án từ file CSV")
    uploaded_csv = st.file_uploader("Tải lên file CSV tiến độ dự án", type=["csv"], key="dashboard_csv")
    if uploaded_csv and st.button("Thêm vào dashboard"):
        try:
            df = pd.read_csv(uploaded_csv)
            required_cols = {"Task", "start_day", "end_day", "progress", "owner"}
            if not required_cols.issubset(df.columns):
                st.error(f"File CSV phải có các cột: {', '.join(required_cols)}")
            else:
                project_name = st.text_input("Tên dự án mới", value=f"Dự án {len(dashboard)+1}", key="new_project_name")
                start_date = df["start_day"].min()
                end_date = df["end_day"].max()
                dashboard.append({
                    "name": project_name,
                    "start_date": start_date,
                    "end_date": end_date,
                    "tasks": df.to_dict(orient="records"),
                    "df": df
                })
                save_dashboard(dashboard)
                st.success(f"Đã thêm dự án '{project_name}' vào dashboard!")
        except Exception as e:
            st.error(f"Lỗi đọc file CSV: {e}")

    # Hiển thị danh sách dự án
    if dashboard:
        st.subheader("Danh sách dự án")
        project_names = [p['name'] for p in dashboard]
        selected_project = st.selectbox("Chọn dự án để xem chi tiết", project_names, key="dashboard_select")
        project = next(p for p in dashboard if p['name'] == selected_project)
        st.markdown(f"**Ngày bắt đầu:** {project['start_date']}  |  **Ngày kết thúc:** {project['end_date']}")
        st.dataframe(pd.DataFrame(project['tasks']))
        # Vẽ Gantt chart
        df = project['df'].copy()
        df["start_day"] = pd.to_datetime(df["start_day"], dayfirst=True, errors="coerce")
        df["end_day"] = pd.to_datetime(df["end_day"], dayfirst=True, errors="coerce")
        fig = px.timeline(df, x_start="start_day", x_end="end_day", y="Task", color="progress", title="Gantt Chart")
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Chưa có dự án nào trong dashboard. Hãy upload file CSV để thêm dự án mới!")

def contract_analysis_tab():
    st.header(" Phân tích hợp đồng (Contract Analysis)")
    uploaded_file = st.file_uploader("Tải lên file hợp đồng (Word/PDF)", type=["docx", "pdf"], key="contract_file")
    lang = st.selectbox("Ngôn ngữ phân tích", ["vi", "en"], key="contract_lang")
    if uploaded_file and st.button("Phân tích hợp đồng"):
        files = {"contract_file": uploaded_file}
        data = {"lang": lang}
        with st.spinner("Đang phân tích hợp đồng..."):
            resp = requests.post(f"{CONTRACT_API_URL}/analyze", files=files, data=data)
        if resp.status_code == 200:
            st.success("Kết quả phân tích:")
            st.write(resp.json().get('analysis_result', 'Không có kết quả.'))
        else:
            st.error(f"Lỗi: {resp.text}")

def extract_gantt_tab():
    st.header("📑 Trích xuất Gantt chart từ hợp đồng")
    uploaded_file = st.file_uploader("Tải lên file Word hợp đồng hoặc nhập URL", type=["docx"], key="gantt_file")
    contract_url = st.text_input("Hoặc nhập URL file Word hợp đồng", key="gantt_url")
    if (uploaded_file or contract_url) and st.button("Trích xuất Gantt chart"):
        files = {"contract_file": uploaded_file} if uploaded_file else None
        data = {"contract_url": contract_url} if contract_url else None
        with st.spinner("Đang trích xuất..."):
            resp = requests.post(f"{GANTT_API_URL}/extract-gantt", files=files, data=data)
        if resp.status_code == 200:
            result = resp.json()
            st.success("Kết quả trích xuất:")
            st.markdown(f"**Đường dẫn file CSV:** {result.get('csv_path','')}  ")
            st.markdown(f"**Đường dẫn DB:** {result.get('db_path','')}")
            st.dataframe(pd.DataFrame(result.get('preview', [])), use_container_width=True)
            if result.get('gantt_chart_base64'):
                st.image(base64.b64decode(result['gantt_chart_base64']), caption="Gantt Chart")
        else:
            st.error(f"Lỗi: {resp.text}")

def risk_analysis_tab():
    st.header("⚠️ Phân tích rủi ro tiến độ dự án")
    uploaded_csv = st.file_uploader("Tải lên file CSV tiến độ dự án", type=["csv"], key="risk_csv")
    if uploaded_csv and st.button("Phân tích rủi ro"):
        files = {"csv_file": uploaded_csv}
        with st.spinner("Đang phân tích rủi ro..."):
            resp = requests.post(f"{RISK_API_URL}/analyze-risk", files=files)
        if resp.status_code == 200:
            result = resp.json()
            st.success("Kết quả phân tích rủi ro:")
            st.write(result.get('result', 'Không có kết quả.'))
        else:
            st.error(f"Lỗi: {resp.text}")

def main():
    st.title("ERGID - Nền tảng quản lý dự án & hợp đồng")
    tabs = ["Dashboard Dự án", "Phân tích hợp đồng", "Trích xuất Gantt từ hợp đồng", "Phân tích rủi ro"]
    tab = st.sidebar.radio("Chức năng", tabs)
    if tab == "Dashboard Dự án":
        dashboard_tab()
    elif tab == "Phân tích hợp đồng":
        contract_analysis_tab()
    elif tab == "Trích xuất Gantt từ hợp đồng":
        extract_gantt_tab()
    elif tab == "Phân tích rủi ro":
        risk_analysis_tab()

if __name__ == "__main__":
    main()