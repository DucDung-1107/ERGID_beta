
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from matplotlib.dates import DateFormatter, AutoDateLocator
import re



def parse_dates_with_default_year(date_str, default_year=None):
    if default_year is None:
        default_year = datetime.now().year
    if isinstance(date_str, str) and re.match(r"^\d{1,2}/\d{1,2}$", date_str.strip()):
        return f"{date_str.strip()}/{default_year}"
    return date_str

df = pd.read_csv("database/contract_04_2024.ERP.NB_enhanced_20250821235753.csv")
df["start_day"] = df["start_day"].apply(parse_dates_with_default_year)
df["end_day"] = df["end_day"].apply(parse_dates_with_default_year)
df["start_day"] = pd.to_datetime(df["start_day"], format='%d/%m/%Y', errors='coerce')
df["end_day"] = pd.to_datetime(df["end_day"], format='%d/%m/%Y', errors='coerce')
df["Duration"] = (df["end_day"] - df["start_day"]).dt.days + 1  # inclusive

# 2) Hàm vẽ Gantt chart
def plot_gantt(dataframe: pd.DataFrame, outfile: str = "gantt_example.png"):
    df_ = dataframe.copy()
    df_.sort_values("start_day", inplace=True)
    y_pos = range(len(df_))

    fig, ax = plt.subplots(figsize=(10, 4 + len(df_) * 0.3))

    # Vẽ thanh thời gian cho từng task
    ax.barh(
        y=list(y_pos),
        width=(df_["end_day"] - df_["start_day"]).dt.days + 1,
        left=df_["start_day"].map(pd.Timestamp.to_pydatetime),
        height=0.45,
        color="skyblue",
        edgecolor="black"
    )

    # Xử lý cột progress: chuyển về số, nếu không chuyển được thì cho = 0
    progress_numeric = pd.to_numeric(df_["progress"], errors="coerce").fillna(0)
    progress_width_days = ((df_["end_day"] - df_["start_day"]).dt.days + 1) * (progress_numeric / 100.0)
    ax.barh(
        y=list(y_pos),
        width=progress_width_days,
        left=df_["start_day"].map(pd.Timestamp.to_pydatetime),
        height=0.2,
        color="green"
    )

    # Trục Y
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(df_["Task"])
    ax.invert_yaxis()  # để task đầu tiên ở trên

    # Format trục X (ngày tháng)
    locator = AutoDateLocator()
    formatter = DateFormatter("%Y-%m-%d")
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(formatter)
    fig.autofmt_xdate()

    ax.set_xlabel("Date")
    ax.set_title("Project Gantt Chart")
    fig.tight_layout()
    fig.savefig(outfile, dpi=150, bbox_inches="tight")
    plt.show()

# 3) Vẽ Gantt chart
plot_gantt(df)

