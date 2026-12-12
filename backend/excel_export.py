"""Generate multi-sheet Excel workbook with stage JSONs and live COUNTIF/COUNTIFS formulas."""

import json
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from config import ALLOWED_ARTISAN_GROUPS, ALLOWED_CATEGORIES


def build_excel_workbook(records: list[dict]) -> bytes:
    wb = Workbook()

    # Sheet 1: Full 4-stage pipeline rows + stored JSON per step
    ws1 = wb.active
    ws1.title = "Reviews_Pipeline"
    headers = [
        "review_id",
        "date",
        "artisan_group",
        "product",
        "rating",
        "raw_review",
        "stage1_cleaned_text",
        "stage1_json",
        "stage2_json",
        "ai_category",
        "final_category",
        "confidence",
        "needs_human_review",
        "human_status",
        "reply_draft",
        "reply_status",
    ]
    ws1.append(headers)
    header_fill = PatternFill("solid", fgColor="1E293B")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws1[1]:
        cell.fill = header_fill
        cell.font = header_font

    for r in records:
        s1 = r.get("stage1") or {}
        s2 = r.get("stage2") or {}
        s4 = r.get("stage4") or {}
        ws1.append([
            r.get("review_id", ""),
            r.get("date", ""),
            r.get("final_artisan_group") or r.get("artisan_group", ""),
            r.get("product", ""),
            r.get("rating", ""),
            r.get("raw_review", ""),
            s1.get("cleaned_text", ""),
            json.dumps(s1, ensure_ascii=False) if s1 else "",
            json.dumps(s2, ensure_ascii=False) if s2 else "",
            s2.get("category", ""),
            r.get("final_category") or s2.get("category", ""),
            s2.get("confidence", ""),
            str(s2.get("needs_human_review", "")) if s2 else "",
            r.get("human_status", "Not Analyzed"),
            s4.get("reply_draft", ""),
            r.get("reply_status", "Pending"),
        ])

    last_row = max(2, len(records) + 1)

    # Sheet 2: Stage 3 Formula Verification (live Excel COUNTIF & COUNTIFS)
    ws2 = wb.create_sheet("Formula_Verification")
    ws2.append(["Category", "AI_Count_Formula", "Final_Verified_Count_Formula", "Difference"])
    for cell in ws2[1]:
        cell.fill = header_fill
        cell.font = header_font

    for idx, cat in enumerate(ALLOWED_CATEGORIES, start=2):
        ws2.append([
            cat,
            f'=COUNTIF(Reviews_Pipeline!$J$2:$J${last_row}, A{idx})',
            f'=COUNTIF(Reviews_Pipeline!$K$2:$K${last_row}, A{idx})',
            f'=B{idx}-C{idx}',
        ])

    # Artisan Group x Category Matrix using COUNTIFS
    matrix_start = len(ALLOWED_CATEGORIES) + 4
    ws2.cell(row=matrix_start, column=1, value="Artisan Group vs Complaint Matrix (COUNTIFS)").font = Font(bold=True)
    header_row = matrix_start + 1
    ws2.cell(row=header_row, column=1, value="Artisan Group").font = Font(bold=True)
    for col_idx, cat in enumerate(ALLOWED_CATEGORIES, start=2):
        ws2.cell(row=header_row, column=col_idx, value=cat).font = Font(bold=True)

    artisan_list = [ag for ag in ALLOWED_ARTISAN_GROUPS if ag != "Unknown"]
    for row_offset, ag in enumerate(artisan_list, start=1):
        r_num = header_row + row_offset
        ws2.cell(row=r_num, column=1, value=ag)
        for col_idx in range(2, len(ALLOWED_CATEGORIES) + 2):
            col_letter = ws2.cell(row=header_row, column=col_idx).column_letter
            ws2.cell(
                row=r_num,
                column=col_idx,
                value=f'=COUNTIFS(Reviews_Pipeline!$C$2:$C${last_row}, $A{r_num}, Reviews_Pipeline!$K$2:$K${last_row}, {col_letter}${header_row})',
            )

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
