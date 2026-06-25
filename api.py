# -*- coding: utf-8 -*-
"""
Created on Tue Jun  9 16:16:04 2026

@author: Tristan
"""

import os
import subprocess
import platform
from parsers.word_parser import parse_word
from parsers.excel_parser import parse_excel
from parsers.pdf_parser import parse_pdf

SUPPORTED_EXT = {'.docx', '.xlsx', '.xls', '.pdf'}

class FileSearchAPI:
    def __init__(self):
        self._index = {}
        self._directory = ''

    def set_directory(self, path: str) -> dict:
        if not os.path.isdir(path):
            return {'success': False, 'message': '目录不存在'}
        self._directory = path
        self._index = {}
        files = []
        for fname in sorted(os.listdir(path)):
            ext = os.path.splitext(fname)[1].lower()
            if ext in SUPPORTED_EXT:
                files.append({'name': fname, 'path': os.path.join(path, fname)})
        return {'success': True, 'files': files}

    def build_index(self, filepaths: list) -> dict:
        errors = []
        for fp in filepaths:
            ext = os.path.splitext(fp)[1].lower()
            try:
                if ext == '.docx':
                    self._index[fp] = parse_word(fp)
                elif ext in ('.xlsx', '.xls'):
                    self._index[fp] = parse_excel(fp)
                elif ext == '.pdf':
                    self._index[fp] = parse_pdf(fp)
            except Exception as e:
                errors.append(f'{os.path.basename(fp)}: {str(e)}')
        return {'success': True, 'indexed': len(self._index), 'errors': errors}


    def search(self, keyword: str, filepaths: list, scope: str = 'all', match: str = 'exact') -> dict:
        if not keyword.strip():
            return {'success': False, 'message': '请输入检索词'}
        keyword_lower = keyword.lower()
        results = []
        for fp in filepaths:
            if fp not in self._index:
                continue
            hits = []
            for chunk in self._index[fp]:
                if scope != 'all':
                    if chunk.get('scope', 'other') != scope:
                        continue
                text = chunk['text']
                text_lower = text.lower()
    
                if match == 'exact':
                    # 精确匹配：关键词去空格后连续出现
                    text_norm = text_lower.replace(' ', '')
                    kw_norm = keyword_lower.replace(' ', '')
                    if kw_norm not in text_norm:
                        continue
                    idx = text_lower.find(keyword_lower)
                    if idx == -1:
                        norm_idx = text_norm.find(kw_norm)
                        count = 0
                        idx = 0
                        for i, ch in enumerate(text_lower):
                            if ch != ' ':
                                if count == norm_idx:
                                    idx = i
                                    break
                                count += 1
                else:
                    # 模糊匹配：关键词每个字按顺序出现即可
                    import re
                    pattern = '.*?'.join(re.escape(c) for c in keyword_lower.replace(' ', ''))
                    m = re.search(pattern, text_lower)
                    if not m:
                        continue
                    idx = m.start()
    
                start = max(0, idx - 50)
                end = min(len(text), idx + len(keyword) + 50)
                snippet = ('...' if start > 0 else '') + text[start:end] + ('...' if end < len(text) else '')
                hits.append({
                    'section': chunk['section'],
                    'page': chunk['page'],
                    'snippet': snippet,
                    'keyword_start': idx - start + (3 if start > 0 else 0)
                })
            if hits:
                results.append({
                    'filepath': fp,
                    'filename': os.path.basename(fp),
                    'hit_count': len(hits),
                    'hits': hits
                })
        return {'success': True, 'results': results, 'total_files': len(results)}
           

    def render_page(self, filepath: str, page: int) -> dict:
        """将 PDF 指定页渲染为 base64 图片，同时返回该页文本"""
        import base64
        ext = os.path.splitext(filepath)[1].lower()
        if ext != '.pdf':
            return {'success': False, 'message': '仅支持 PDF 预览'}
        if not os.path.exists(filepath):
            return {'success': False, 'message': '文件不存在'}
        try:
            import fitz
            doc = fitz.open(filepath)
            page_idx = max(0, min(page - 1, len(doc) - 1))
            pg = doc[page_idx]
            # 渲染为图片，150 DPI 清晰度足够阅读
            mat = fitz.Matrix(150 / 72, 150 / 72)
            pix = pg.get_pixmap(matrix=mat)
            img_bytes = pix.tobytes('png')
            img_b64 = base64.b64encode(img_bytes).decode('utf-8')
            # 提取该页文本
            text = pg.get_text('text').strip()
            total = len(doc)
            doc.close()
            return {
                'success': True,
                'image': img_b64,
                'text': text,
                'page': page,
                'total_pages': total
            }

        except Exception as e:
            return {'success': False, 'message': str(e)}

                
    """
    def open_file(self, filepath: str, page: int, keyword: str = '') -> dict:

        if not os.path.exists(filepath):
            return {'success': False, 'message': '文件不存在'}
        system = platform.system()
        ext = os.path.splitext(filepath)[1].lower()
        try:
            if system == 'Windows':
                if ext == '.pdf':
                    # PDF 用 Adobe 打开并跳转页码
                    adobe = self._find_adobe()
                    if adobe:
                        subprocess.Popen([adobe, '/A', f'page={page}', filepath])
                    else:
                        os.startfile(filepath)
                elif ext == '.docx':
                    # Word 用系统默认程序打开
                    os.startfile(filepath)
                elif ext in ('.xlsx', '.xls'):
                    # Excel 用系统默认程序打开
                    os.startfile(filepath)
                else:
                    os.startfile(filepath)
            elif system == 'Darwin':
                subprocess.Popen(['open', filepath])
            else:
                subprocess.Popen(['xdg-open', filepath])
            return {'success': True}
        except Exception as e:
            return {'success': False, 'message': str(e)}
    """
    def open_file(self, filepath: str, page: int, keyword: str = '') -> dict:
        if not os.path.exists(filepath):
            return {'success': False, 'message': '文件不存在'}
        system = platform.system()
        ext = os.path.splitext(filepath)[1].lower()
        try:
            if system == 'Windows':
                if ext == '.pdf':
                    adobe = self._find_adobe()
                    if adobe:
                        subprocess.Popen([adobe, '/A', f'page={page}', filepath])
                    else:
                        os.startfile(filepath)
    
                elif ext == '.docx':
                    self._open_word(filepath, page, keyword)
    
                elif ext in ('.xlsx', '.xls'):
                    self._open_excel(filepath, page, keyword)
    
                else:
                    os.startfile(filepath)
    
            elif system == 'Darwin':
                subprocess.Popen(['open', filepath])
            else:
                subprocess.Popen(['xdg-open', filepath])
    
            return {'success': True}
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    '''
    def _open_word(self, filepath: str, page: int, keyword: str = '') -> None:
        """用 Word COM 接口打开并定位到关键词位置"""
        try:
            import win32com.client
            word = win32com.client.Dispatch('Word.Application.1')
            word.Visible = True
            doc = word.Documents.Open(filepath)
            if keyword:
                # 用 Find 功能定位到关键词第一次出现的位置
                find = word.Selection.Find
                find.Text = keyword
                find.Forward = True
                find.Wrap = 1  # wdFindContinue
                find.Execute()
            else:
                # 没有关键词则跳转到指定页码
                word.Selection.GoTo(1, 2, page)  # wdGoToPage, wdGoToAbsolute
        except Exception:
            # COM 调用失败则兜底用系统默认打开
            os.startfile(filepath)
    
    
    def _open_excel(self, filepath: str, page: int, keyword: str = '') -> None:
        """用 Excel COM 接口打开并定位到关键词所在单元格"""
        try:
            import win32com.client
            excel = win32com.client.Dispatch('Excel.Application.1')
            excel.Visible = True
            wb = excel.Workbooks.Open(filepath)
            # page 在 Excel 里对应行号，section 对应 sheet 名
            # 找到包含关键词的 sheet
            if keyword:
                for sheet in wb.Sheets:
                    try:
                        # 在当前 sheet 里搜索关键词
                        found = sheet.Cells.Find(
                            What=keyword,
                            LookIn=-4163,   # xlValues
                            LookAt=2,       # xlPart
                            SearchOrder=1,  # xlByRows
                        )
                        if found:
                            sheet.Activate()
                            found.Select()
                            break
                    except Exception:
                        continue
            else:
                # 没有关键词则跳转到对应行
                wb.Sheets(1).Activate()
                wb.Sheets(1).Cells(page, 1).Select()
        except Exception:
            os.startfile(filepath)
    '''

    def _open_word(self, filepath: str, page: int, keyword: str = '') -> None:
        try:
            import win32com.client
            import win32com.client.gencache
            # 获取或创建 Word 实例，优先连接已运行的 Office Word
            try:
                word = win32com.client.GetActiveObject('Word.Application.1')
            except Exception:
                word = win32com.client.Dispatch('Word.Application')
            word.Visible = True
            # 检查文件是否已经打开
            doc = None
            for d in word.Documents:
                if os.path.normcase(d.FullName) == os.path.normcase(filepath):
                    doc = d
                    break
            if doc is None:
                doc = word.Documents.Open(filepath)
            doc.Activate()
            if keyword:
                find = word.Selection.Find
                find.ClearFormatting()
                find.Text = keyword
                find.Forward = True
                find.Wrap = 1       # wdFindContinue
                find.MatchCase = False
                find.Execute()
            else:
                word.Selection.GoTo(1, 2, page)  # wdGoToPage, wdGoToAbsolute
        except Exception:
            os.startfile(filepath)
    
    
    def _open_excel(self, filepath: str, page: int, keyword: str = '') -> None:
        try:
            import win32com.client
            # 获取或创建 Excel 实例
            try:
                excel = win32com.client.GetActiveObject('Excel.Application.1')
            except Exception:
                excel = win32com.client.Dispatch('Excel.Application')
            excel.Visible = True
            # 检查文件是否已经打开
            wb = None
            for w in excel.Workbooks:
                if os.path.normcase(w.FullName) == os.path.normcase(filepath):
                    wb = w
                    break
            if wb is None:
                wb = excel.Workbooks.Open(filepath)
            wb.Activate()
            if keyword:
                for sheet in wb.Sheets:
                    try:
                        found = sheet.Cells.Find(
                            What=keyword,
                            LookIn=-4163,   # xlValues
                            LookAt=2,       # xlPart
                            SearchOrder=1,  # xlByRows
                        )
                        if found:
                            sheet.Activate()
                            found.Select()
                            excel.Goto(found)
                            break
                    except Exception:
                        continue
            else:
                wb.Sheets(1).Activate()
                wb.Sheets(1).Cells(page, 1).Select()
        except Exception:
            os.startfile(filepath)
    
    
    def select_directory(self) -> dict:
        """调用系统文件夹选择对话框"""
        import webview
        result = webview.windows[0].create_file_dialog(
            dialog_type=webview.FileDialog.FOLDER
        )
        if result and len(result) > 0:
            return {'success': True, 'path': result[0]}
        return {'success': False, 'message': '未选择目录'}


    def _find_adobe(self) -> str:
        candidates = [
            r'C:\Program Files\Adobe\Acrobat DC\Acrobat\Acrobat.exe',
            r'C:\Program Files (x86)\Adobe\Acrobat DC\Acrobat\Acrobat.exe',
            r'C:\Program Files\Adobe\Acrobat Reader DC\Reader\AcroRd32.exe',
            r'C:\Program Files (x86)\Adobe\Acrobat Reader DC\Reader\AcroRd32.exe',
        ]
        for c in candidates:
            if os.path.exists(c):
                return c
        return ''
    

    def set_directory(self, path: str) -> dict:
        if not os.path.isdir(path):
            return {'success': False, 'message': '目录不存在'}
        self._directory = path
        self._index = {}
        files = []
        # os.walk 递归遍历所有子目录
        for root, dirs, fnames in os.walk(path):
            # 跳过隐藏文件夹（以 . 开头）
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            for fname in sorted(fnames):
                ext = os.path.splitext(fname)[1].lower()
                if ext in SUPPORTED_EXT:
                    full_path = os.path.join(root, fname)
                    # 计算相对路径，便于在文件列表里显示层级
                    rel_path = os.path.relpath(full_path, path)
                    files.append({
                        'name': rel_path,       # 显示相对路径，包含子文件夹名
                        'path': full_path       # 传给索引和打开文件用完整路径
                    })
        return {'success': True, 'files': files}
    
