# -*- coding: utf-8 -*-
"""
Created on Tue Jun  9 16:17:36 2026

@author: Tristan
"""


import fitz
import re

# 需要识别的章节关键词
SCOPE_KEYWORDS = {
    'notes': ['七、合并财务报表项目注释', '七、合并财务报表'],
    'fs':    ['二、财务报表'],
}

def _detect_scope_from_text(text: str) -> str | None:
    """如果当前行是章节标题，返回对应 scope，否则返回 None"""
    for scope, keywords in SCOPE_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                return scope
    return None

def parse_pdf(filepath: str) -> list:
    doc = fitz.open(filepath)
    chunks = []
    current_section = ''
    current_scope = 'other'
    for page_num in range(len(doc)):
        page = doc[page_num]
        blocks = page.get_text('dict')['blocks']
        for block in blocks:
            if block.get('type') != 0:
                continue
            for line in block.get('lines', []):
                line_text = ' '.join(
                    span['text'] for span in line.get('spans', [])
                ).strip()
                if not line_text:
                    continue
                # 先检查是否是目标章节标题
                detected = _detect_scope_from_text(line_text)
                if detected:
                    current_section = line_text
                    current_scope = detected
                else:
                    # 非目标章节，仍然更新 section 名称用于显示
                    spans = line.get('spans', [])
                    if spans:
                        font_size = spans[0].get('size', 0)
                        flags = spans[0].get('flags', 0)
                        is_bold = bool(flags & 2**4)
                        if font_size >= 14 or is_bold:
                            current_section = line_text
                            # 只有进入新的大章节时才重置 scope
                            # 判断是否是顶级章节（一、二、三...或第X节）
                            if re.match(r'^(第[一二三四五六七八九十]+[节章]|[一二三四五六七八九十]+、)', line_text):
                                current_scope = 'other'
                chunks.append({
                    'section': current_section,
                    'page': page_num + 1,
                    'text': line_text,
                    'scope': current_scope
                })
    doc.close()
    return chunks
