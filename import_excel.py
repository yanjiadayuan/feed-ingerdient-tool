import sqlite3
from pathlib import Path
from openpyxl import load_workbook
from collections import Counter

#定义文件路径
HERE = Path(__file__).parent
XLSX = HERE / "6_猪饲料原料相对性价比评价工具2.0(1).xlsx"
DB = HERE / "feed.db"

#SQL数据集
DDL = """
CREATE TABLE IF NOT EXISTS feed_ingredient (
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    price_actual REAL, price_relative REAL,
    moisture REAL, dm REAL, cp REAL, tp REAL, npp REAL,
    de REAL, me REAL, ne REAL,
    lys REAL, met REAL, mcys REAL, thr REAL,
    sidc_lys REAL, sidc_met REAL, sidc_mcys REAL, sidc_thr REAL,
    kind TEXT,
    PRIMARY KEY (code, name)
);
"""

#建立连接
def get_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

#创建表格
def init_db():
    with get_conn() as conn:
        conn.execute(DDL)

def import_excel():
    wb = load_workbook(XLSX,data_only=True)
    ws = wb[wb.sheetnames[0]]      # 取第一张表，不用记名字
    rows = []
    for r in range(5, ws.max_row + 1):
        code = ws[f"I{r}"].value
        if code is None:
            continue
        rows.append((
            str(code),
            ws[f"J{r}"].value,
            ws[f"K{r}"].value,
            ws[f"L{r}"].value,
            ws[f"M{r}"].value,
            ws[f"N{r}"].value,
            ws[f"O{r}"].value,
            ws[f"P{r}"].value,
            ws[f"Q{r}"].value,
            ws[f"R{r}"].value,
            ws[f"S{r}"].value,
            ws[f"T{r}"].value,
            ws[f"U{r}"].value,
            ws[f"V{r}"].value,
            ws[f"W{r}"].value,
            ws[f"X{r}"].value,
            ws[f"Y{r}"].value,
            ws[f"Z{r}"].value,
            ws[f"AA{r}"].value,
            ws[f"AB{r}"].value,
            ws[f"AC{r}"].value
        ))

    with get_conn() as conn:
        conn.executemany(
            "INSERT OR REPLACE INTO feed_ingredient VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            rows,
        )
    return rows

if __name__ == "__main__":
    init_db()
    rows = import_excel()
    print(f"导入了 {len(rows)} 条数据")
    print(Counter(row[-1] for row in rows))  # 统计每种原料类型的数量

    #查库
    with get_conn() as conn:
        print(conn.execute("SELECT count(*) FROM feed_ingredient").fetchone()[0])