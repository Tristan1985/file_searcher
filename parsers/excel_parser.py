# -*- coding: utf-8 -*-
"""
Created on Tue Jun  9 16:17:19 2026

@author: Tristan
"""

import openpyxl

def parse_excel(filepath: str) -> list:
    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    chunks = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), start=1):
            row_text = ' '.join(str(cell) for cell in row if cell is not None)
            if row_text.strip():
                chunks.append({
                    'section': sheet_name,
                    'page': row_idx,   # Excel 用行号替代页码
                    'text': row_text
                })
    wb.close()
    return chunks
