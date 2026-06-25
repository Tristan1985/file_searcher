# -*- coding: utf-8 -*-
"""
Created on Tue Jun  9 16:15:41 2026

@author: Tristan
"""

import webview
from api import FileSearchAPI

if __name__ == '__main__':
    api = FileSearchAPI()
    window = webview.create_window(
        title='跨文件内容搜索工具',
        url='ui/index.html',
        js_api=api,
        width=1100,
        height=750,
        min_size=(800, 600)
    )
    webview.start(debug=False)  # 先开 debug，方便排查
