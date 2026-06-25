# -*- coding: utf-8 -*-
"""
Created on Tue Jun  9 16:16:40 2026

@author: Tristan
"""

from docx import Document
import re

HEADING_STYLES = {'heading 1', 'heading 2', 'heading 3',
                  '标题 1', '标题 2', '标题 3', '标题1', '标题2', '标题3'}

def parse_word(filepath: str) -> list:
    doc = Document(filepath)
    chunks = []
    current_section = '（无标题）'
    estimated_page = 1
    char_count = 0
    CHARS_PER_PAGE = 1000  # 估算每页字符数

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style_name = para.style.name.lower() if para.style else ''
        if any(h in style_name for h in HEADING_STYLES):
            current_section = text
        char_count += len(text)
        estimated_page = max(1, char_count // CHARS_PER_PAGE + 1)
        chunks.append({
            'section': current_section,
            'page': estimated_page,
            'text': text
        })
    return chunks
