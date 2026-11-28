"""
Step 4: build the Excel dashboard (dashboard/Olist_Sales_Dashboard.xlsx).

The workbook has small summary tables (one row per year, state and category,
etc.) and a Dashboard sheet. Everything on the Dashboard is a SUMIFS / COUNTIFS
formula over those tables, driven by two dropdown filters (Year and State),
so changing a filter updates every number and chart.

Run: python scripts/04_build_excel_dashboard.py
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "dashboard" / "Olist_Sales_Dashboard.xlsx"
OUT.parent.mkdir(exist_ok=True)

FONT = "Arial"
NAVY = "1F3B57"
BLUE = "2F5D8A"
LIGHT = "EAF0F6"
RS = '"R$" #,##0'
thin = Side(style="thin", color="C9D3DD")

# ------------------------------------------------------------------ summary tables
orders = pd.read_csv(CLEAN / "orders.csv")
items = pd.read_csv(CLEAN / "order_items.csv")
orders["year"] = orders["order_month"].str[:4].astype(int)
d = orders[orders["is_delivered"] == 1]

ms = orders.groupby(["year", "order_month", "customer_state"]).agg(
    all_orders=("order_id", "count"),
    cancelled=("order_status", lambda s: s.isin(["canceled", "unavailable"]).sum()),
    reviews=("review_score", "count"),
    review_sum=("review_score", "sum"),
    timed=("is_late", "count"),
    late=("is_late", "sum"),
)
ms = ms.join(d.groupby(["year", "order_month", "customer_state"]).agg(
    delivered=("order_id", "count"), revenue=("sales", "sum"), freight=("freight", "sum")))
ms = ms.fillna(0).reset_index()
ms = ms[["year", "order_month", "customer_state", "all_orders", "delivered", "cancelled",
         "revenue", "freight", "timed", "late", "reviews", "review_sum"]]

cat = (items.merge(d[["order_id", "year", "customer_state"]], on="order_id")
       .groupby(["year", "customer_state", "category"])
       .agg(items=("order_item_id", "count"), revenue=("price", "sum")).reset_index())

dl = orders.dropna(subset=["days_vs_estimate", "review_score"]).copy()
dl["delivery_group"] = pd.cut(dl["days_vs_estimate"], [-1000, -7, 0, 3, 7, 1000],
                              labels=["1+ week early", "On time", "1-3 days late",
                                      "4-7 days late", "1+ week late"]).astype(str)
dl = (dl.groupby(["year", "customer_state", "delivery_group"])
      .agg(orders=("order_id", "count"), review_sum=("review_score", "sum")).reset_index())

pay = (d.dropna(subset=["payment_type"])
       .groupby(["year", "customer_state", "payment_type"])
       .agg(orders=("order_id", "count"), revenue=("sales", "sum")).reset_index())

months = sorted(orders["order_month"].unique())
states = d.groupby("customer_state")["sales"].sum().sort_values(ascending=False).index.tolist()
categories = sorted(cat["category"].unique())
groups = ["1+ week early", "On time", "1-3 days late", "4-7 days late", "1+ week late"]
payments = d["payment_type"].value_counts().index.tolist()

wb = Workbook()
wb.properties.creator = "Devangi Singh"
wb.properties.lastModifiedBy = "Devangi Singh"
wb.properties.title = "Olist E-commerce Sales Dashboard"


def style_header(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = Font(name=FONT, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def write_table(name, df, formats):
    ws = wb.create_sheet(name)
    ws.append(list(df.columns))
    for row in df.itertuples(index=False):
        ws.append(list(row))
    style_header(ws, 1, len(df.columns))
    for i, col in enumerate(df.columns, start=1):
        letter = get_column_letter(i)
        ws.column_dimensions[letter].width = max(12, len(col) + 3)
        fmt = formats.get(col)
        for r in range(2, len(df) + 2):
            c = ws.cell(row=r, column=i)
            c.font = Font(name=FONT, size=10)
            if fmt:
                c.number_format = fmt
    ws.freeze_panes = "A2"
    return ws, len(df) + 1


ws_ms, n_ms = write_table("Data_MonthState", ms, {"revenue": RS, "freight": RS})
ws_cat, n_cat = write_table("Data_Category", cat, {"revenue": RS})
ws_dl, n_dl = write_table("Data_Delivery", dl, {})
ws_pay, n_pay = write_table("Data_Payment", pay, {"revenue": RS})

# ------------------------------------------------------------------ calculation sheet
calc = wb.create_sheet("Calc")
calc["A1"], calc["B1"] = "Year criterion", '=IF(Dashboard!$C$4="All",">0",Dashboard!$C$4)'
calc["A2"], calc["B2"] = "State criterion", '=IF(Dashboard!$F$4="All","*",Dashboard!$F$4)'
for c in ("A1", "A2"):
    calc[c].font = Font(name=FONT, bold=True)


def rng(ws_name, col, n):
    return f"{ws_name}!${col}$2:${col}${n}"


Y, M, S = "$B$1", None, "$B$2"
MS = lambda col: rng("Data_MonthState", col, n_ms)  # noqa: E731
CA = lambda col: rng("Data_Category", col, n_cat)  # noqa: E731
DL = lambda col: rng("Data_Delivery", col, n_dl)  # noqa: E731
PY = lambda col: rng("Data_Payment", col, n_pay)  # noqa: E731

# Monthly trend (state filter only, so the full timeline always shows)
calc["A4"], calc["B4"], calc["C4"] = "Month", "Revenue (R$)", "Delivered orders"
for i, m in enumerate(months, start=5):
    calc[f"A{i}"] = m
    calc[f"B{i}"] = f'=SUMIFS({MS("G")},{MS("B")},A{i},{MS("C")},{S})'
    calc[f"C{i}"] = f'=SUMIFS({MS("E")},{MS("B")},A{i},{MS("C")},{S})'
    calc[f"B{i}"].number_format = RS
m_first, m_last = 5, 4 + len(months)

# Revenue by state (year filter only)
r0 = m_last + 3
calc[f"A{r0}"], calc[f"B{r0}"] = "State", "Revenue (R$)"
for i, s in enumerate(states, start=r0 + 1):
    calc[f"A{i}"] = s
    calc[f"B{i}"] = f'=SUMIFS({MS("G")},{MS("C")},A{i},{MS("A")},{Y})'
    calc[f"B{i}"].number_format = RS
s_first, s_last = r0 + 1, r0 + len(states)

# All categories, then the top 10 picked with LARGE + INDEX/MATCH
c0 = s_last + 3
calc[f"A{c0}"], calc[f"B{c0}"], calc[f"C{c0}"] = "Category", "Revenue (R$)", "Revenue + tie-breaker"
for i, c in enumerate(categories, start=c0 + 1):
    calc[f"A{i}"] = c
    calc[f"B{i}"] = f'=SUMIFS({CA("E")},{CA("C")},A{i},{CA("A")},{Y},{CA("B")},{S})'
    calc[f"C{i}"] = f"=B{i}+ROW()/1000000"
    calc[f"B{i}"].number_format = RS
cat_first, cat_last = c0 + 1, c0 + len(categories)

t0 = cat_last + 3
calc[f"A{t0}"], calc[f"B{t0}"], calc[f"C{t0}"] = "Top 10 category", "Revenue (R$)", "Rank"
for k in range(1, 11):
    r = t0 + k
    calc[f"C{r}"] = k
    key = f"LARGE($C${cat_first}:$C${cat_last},C{r})"
    calc[f"A{r}"] = f"=INDEX($A${cat_first}:$A${cat_last},MATCH({key},$C${cat_first}:$C${cat_last},0))"
    calc[f"B{r}"] = f"=INDEX($B${cat_first}:$B${cat_last},MATCH({key},$C${cat_first}:$C${cat_last},0))"
    calc[f"B{r}"].number_format = RS
top_first, top_last = t0 + 1, t0 + 10

# Reviews by delivery timing
g0 = top_last + 3
calc[f"A{g0}"], calc[f"B{g0}"], calc[f"C{g0}"] = "Delivery timing", "Avg review score", "Orders"
for i, g in enumerate(groups, start=g0 + 1):
    calc[f"A{i}"] = g
    n = f'SUMIFS({DL("D")},{DL("C")},A{i},{DL("A")},{Y},{DL("B")},{S})'
    tot = f'SUMIFS({DL("E")},{DL("C")},A{i},{DL("A")},{Y},{DL("B")},{S})'
    calc[f"C{i}"] = f"={n}"
    calc[f"B{i}"] = f"=IF(C{i}=0,0,{tot}/C{i})"
    calc[f"B{i}"].number_format = "0.00"
g_first, g_last = g0 + 1, g0 + len(groups)

# Payment methods
p0 = g_last + 3
calc[f"A{p0}"], calc[f"B{p0}"], calc[f"C{p0}"] = "Payment method", "Orders", "Share of orders"
for i, p in enumerate(payments, start=p0 + 1):
    calc[f"A{i}"] = p
    calc[f"B{i}"] = f'=SUMIFS({PY("D")},{PY("C")},A{i},{PY("A")},{Y},{PY("B")},{S})'
for i in range(p0 + 1, p0 + 1 + len(payments)):
    calc[f"C{i}"] = f"=IF(SUM($B${p0 + 1}:$B${p0 + len(payments)})=0,0,B{i}/SUM($B${p0 + 1}:$B${p0 + len(payments)}))"
    calc[f"C{i}"].number_format = "0.0%"
p_first, p_last = p0 + 1, p0 + len(payments)

for row in (4, r0, c0, t0, g0, p0):
    for col in "ABC":
        calc[f"{col}{row}"].font = Font(name=FONT, bold=True)
calc.column_dimensions["A"].width = 30
calc.column_dimensions["B"].width = 18
calc.column_dimensions["C"].width = 22

# ------------------------------------------------------------------ dashboard
ws = wb["Sheet"]
ws.title = "Dashboard"
wb.move_sheet("Dashboard", offset=-wb.index(wb["Dashboard"]))
ws.sheet_view.showGridLines = False
for col in range(1, 26):
    ws.column_dimensions[get_column_letter(col)].width = 11

ws["B1"] = "Olist E-commerce Sales Dashboard"
ws["B1"].font = Font(name=FONT, size=18, bold=True, color=NAVY)
ws["B2"] = "Brazil, Jan 2017 - Aug 2018. Revenue = item prices on delivered orders (R$, excluding freight)."
ws["B2"].font = Font(name=FONT, size=10, italic=True, color="555555")

ws["B4"], ws["E4"] = "Year", "State"
ws["C4"], ws["F4"] = "All", "All"
for c in ("B4", "E4"):
    ws[c].font = Font(name=FONT, bold=True)
    ws[c].alignment = Alignment(horizontal="right")
for c in ("C4", "F4"):
    ws[c].font = Font(name=FONT, bold=True, color="0000FF")
    ws[c].fill = PatternFill("solid", fgColor="FFF2CC")
    ws[c].border = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws[c].alignment = Alignment(horizontal="center")
ws["H4"] = "Pick a Year and State in the yellow cells to filter the dashboard."
ws["H4"].font = Font(name=FONT, size=9, italic=True, color="555555")

dv_year = DataValidation(type="list", formula1='"All,2017,2018"', allow_blank=False)
ws.add_data_validation(dv_year)
dv_year.add("C4")
state_list = wb.create_sheet("Lists")
state_list["A1"] = "All"
for i, s in enumerate(sorted(states), start=2):
    state_list[f"A{i}"] = s
dv_state = DataValidation(type="list", formula1=f"=Lists!$A$1:$A${len(states) + 1}", allow_blank=False)
ws.add_data_validation(dv_state)
dv_state.add("F4")

# KPI cards: label row 6, value row 7, each card two columns wide
crit = f'{MS("A")},Calc!$B$1,{MS("C")},Calc!$B$2'
kpis = [
    ("Revenue", f"=SUMIFS({MS('G')},{crit})", RS),
    ("Delivered orders", f"=SUMIFS({MS('E')},{crit})", "#,##0"),
    ("Avg order value", f"=IF(D7=0,0,B7/D7)", '"R$" #,##0.00'),
    ("On-time delivery", f"=IF(SUMIFS({MS('I')},{crit})=0,0,1-SUMIFS({MS('J')},{crit})/SUMIFS({MS('I')},{crit}))", "0.0%"),
    ("Avg review (1-5)", f"=IF(SUMIFS({MS('K')},{crit})=0,0,SUMIFS({MS('L')},{crit})/SUMIFS({MS('K')},{crit}))", "0.00"),
    ("Cancelled / unavailable", f"=IF(SUMIFS({MS('D')},{crit})=0,0,SUMIFS({MS('F')},{crit})/SUMIFS({MS('D')},{crit}))", "0.0%"),
]
for k, (label, formula, fmt) in enumerate(kpis):
    col = 2 + 2 * k
    a, b = get_column_letter(col), get_column_letter(col + 1)
    ws.merge_cells(f"{a}6:{b}6")
    ws.merge_cells(f"{a}7:{b}7")
    ws[f"{a}6"] = label
    ws[f"{a}7"] = formula
    ws[f"{a}6"].font = Font(name=FONT, size=9, bold=True, color="FFFFFF")
    ws[f"{a}7"].font = Font(name=FONT, size=16, bold=True, color=NAVY)
    ws[f"{a}7"].number_format = fmt
    for r, fill in ((6, BLUE), (7, LIGHT)):
        for c in (a, b):
            ws[f"{c}{r}"].fill = PatternFill("solid", fgColor=fill)
            ws[f"{c}{r}"].alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[7].height = 30


def tidy(chart, title, y_title=None):
    chart.title = title
    chart.roundedCorners = False
    chart.legend = None
    chart.x_axis.delete = False
    chart.y_axis.delete = False
    if y_title:
        chart.y_axis.title = y_title
        chart.y_axis.title.overlay = False
    chart.title.overlay = False
    chart.style = 2
    return chart


line = LineChart()
line.add_data(Reference(calc, min_col=2, min_row=4, max_row=m_last), titles_from_data=True)
line.set_categories(Reference(calc, min_col=1, min_row=m_first, max_row=m_last))
tidy(line, "Monthly revenue (State filter)", "R$")
line.y_axis.numFmt = "#,##0"
line.series[0].graphicalProperties.line.solidFill = BLUE
line.series[0].smooth = False
line.height, line.width = 7.5, 17
ws.add_chart(line, "B9")

top = BarChart()
top.type = "bar"
top.add_data(Reference(calc, min_col=2, min_row=t0, max_row=top_last), titles_from_data=True)
top.set_categories(Reference(calc, min_col=1, min_row=top_first, max_row=top_last))
tidy(top, "Top 10 categories by revenue")
top.y_axis.numFmt = "#,##0"
top.x_axis.scaling.orientation = "maxMin"
top.series[0].graphicalProperties.solidFill = BLUE
top.height, top.width = 7.5, 15
ws.add_chart(top, "K9")

st = BarChart()
st.add_data(Reference(calc, min_col=2, min_row=r0, max_row=s_last), titles_from_data=True)
st.set_categories(Reference(calc, min_col=1, min_row=s_first, max_row=s_last))
tidy(st, "Revenue by customer state (Year filter)", "R$")
st.y_axis.numFmt = "#,##0"
st.series[0].graphicalProperties.solidFill = BLUE
st.gapWidth = 40
st.height, st.width = 7.5, 17
ws.add_chart(st, "B25")

rv = BarChart()
rv.add_data(Reference(calc, min_col=2, min_row=g0, max_row=g_last), titles_from_data=True)
rv.set_categories(Reference(calc, min_col=1, min_row=g_first, max_row=g_last))
tidy(rv, "Average review score by delivery timing")
rv.y_axis.scaling.min, rv.y_axis.scaling.max = 0, 5
rv.series[0].graphicalProperties.solidFill = "C8553D"
rv.height, rv.width = 7.5, 15
ws.add_chart(rv, "K25")

pc = BarChart()
pc.add_data(Reference(calc, min_col=3, min_row=p0, max_row=p_last), titles_from_data=True)
pc.set_categories(Reference(calc, min_col=1, min_row=p_first, max_row=p_last))
tidy(pc, "Share of orders by payment method")
pc.y_axis.numFmt = "0%"
pc.series[0].graphicalProperties.solidFill = BLUE
pc.height, pc.width = 7.5, 17
ws.add_chart(pc, "B41")

notes = [
    "How to read this dashboard",
    "Every number and chart is a SUMIFS formula over the Data_ sheets, filtered by the Year and State cells.",
    "Monthly revenue follows the State filter only, so the whole timeline is always visible.",
    "Revenue by state follows the Year filter only, so all states can be compared.",
    "On-time delivery = share of delivered orders that arrived on or before the estimated date.",
    "Source: Brazilian E-Commerce Public Dataset by Olist (Kaggle, CC BY-NC-SA 4.0).",
]
for i, text in enumerate(notes, start=42):
    ws[f"K{i}"] = text
    ws[f"K{i}"].font = Font(name=FONT, size=9, bold=(i == 42), color="333333")

for sheet in wb.worksheets:
    for row in sheet.iter_rows():
        for cell in row:
            if cell.font is None or cell.font.name != FONT:
                cell.font = Font(name=FONT, size=cell.font.size if cell.font else 10,
                                 bold=cell.font.bold if cell.font else False)

wb.move_sheet("Lists", offset=len(wb.sheetnames))
wb.save(OUT)
print(f"Saved {OUT}")
