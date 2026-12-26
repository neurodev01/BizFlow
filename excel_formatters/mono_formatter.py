from io import BytesIO
import pandas as pd
from openpyxl.styles import PatternFill, Font, Border, Side, Alignment
from openpyxl.utils import get_column_letter


def mono_format(
    df: pd.DataFrame,
    period: str = "",
    limit: float = 7_211_598,
    amount_col: str = "amount",
    type_col: str = "transaction_type",
    date_col: str = "date",
    sheet: str = "Transactions",
) -> bytes:
    df = df.copy()

    missing = [c for c in (amount_col, type_col, date_col) if c not in df.columns]
    if missing:
        raise ValueError(f"Немає колонок {missing}. Є: {df.columns.tolist()}")

    df[date_col] = pd.to_datetime(df[date_col])
    if df[date_col].dt.tz is not None:
        df[date_col] = df[date_col].dt.tz_localize(None)

    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=sheet, index=False)
        ws = writer.sheets[sheet]

        thin = Side(style="thin", color="000000")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)

        header_fill = PatternFill("solid", fgColor="FFE699")
        header_font = Font(color="9C5700", size=14)
        red_fill = PatternFill("solid", fgColor="FFC7CE")
        red_font = Font(color="9C0006", size=14)
        green_fill = PatternFill("solid", fgColor="C6EFCE")
        green_font = Font(color="006100", size=14)
        base_font = Font(size=14)

        cols = list(df.columns)
        type_idx = cols.index(type_col) + 1
        amount_idx = cols.index(amount_col) + 1
        date_idx = cols.index(date_col) + 1

        for c in range(1, len(cols) + 1):
            cell = ws.cell(row=1, column=c)
            cell.fill, cell.font, cell.border = header_fill, header_font, border

        for r in range(2, len(df) + 2):
            for c in range(1, len(cols) + 1):
                cell = ws.cell(row=r, column=c)
                cell.font = base_font
                cell.border = border

            type_cell = ws.cell(row=r, column=type_idx)
            if type_cell.value == "expense":
                type_cell.fill, type_cell.font = red_fill, red_font
            elif type_cell.value == "income":
                type_cell.fill, type_cell.font = green_fill, green_font

            ws.cell(row=r, column=date_idx).number_format = "dd.mm.yyyy hh:mm"

        for i, col in enumerate(cols, start=1):
            max_len = max([len(str(col))] + [len(str(v)) for v in df[col].head(500)])
            ws.column_dimensions[get_column_letter(i)].width = min(max_len + 4, 50)

        L = get_column_letter
        sc = len(cols) + 2
        a_l, t_l = L(amount_idx), L(type_idx)
        last = len(df) + 1

        criteria = f'{t_l}2:{t_l}{last},"income"'
        if "to_exclude" in cols:
            e_l = L(cols.index("to_exclude") + 1)
            criteria += f',{e_l}2:{e_l}{last},0'
        income_formula = f'=SUMIFS({a_l}2:{a_l}{last},{criteria})'
        income_title = f"ДОХІД ЗА {period}" if period else "ДОХІД"

        blocks = [
            (1, income_title, income_formula),
            (4, "ЛІМІТ ДЛЯ 2 ГРУПИ", limit),
        ]
        for row, block_title, value in blocks:
            h = ws.cell(row=row, column=sc, value=block_title)
            h.fill, h.font, h.border = header_fill, header_font, border
            v = ws.cell(row=row + 1, column=sc, value=value)
            v.fill, v.font, v.border = green_fill, green_font, border
            v.number_format = '#,##0" грн"'
            v.alignment = Alignment(horizontal="center")

        ws.column_dimensions[L(sc)].width = 28
        ws.freeze_panes = "A2"

    return buffer.getvalue()