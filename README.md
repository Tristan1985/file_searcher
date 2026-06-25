# 📚 跨文件内容搜索工具 (Cross-File Search Tool)

一款面向**财务 / 研究人员**的本地文档批量检索工具，支持在 **PDF / Word / Excel** 多文件中跨文件搜索关键词，并提供页面级预览与定位。基于 **pywebview + Python** 构建，开箱即用，纯本地运行，数据不出本机。

> 适用场景：年报 / 季报研读、招股说明书研究、合同条款检索、批量财报比对等。

---

## ✨ 功能特性

- 📂 **目录扫描**：一键选择文件夹，自动递归识别 PDF / Word / Excel 文件
- 🔍 **跨文件检索**：支持**精确匹配**与**模糊匹配**两种模式
- 🎯 **范围过滤**：可限定在「全文」「财务报表」「报表项目注释」等章节内搜索
- ⭐ **快捷关键词面板**：内置「重点关注 / 资产负债表 / 利润表 / 现金流量表」等关键词分组，支持自定义编辑
- 📑 **页面级预览**：搜索结果可直接在右侧渲染 PDF 页面，高亮命中位置
- 📁 **文件夹批量勾选**：支持按文件夹整体勾选 / 取消，含半选（indeterminate）状态
- 🚀 **手动建立索引**：选择目录后仅扫描文件列表，勾选所需文件后再触发索引，避免无关文件浪费时间

---

## 🖼️ 界面预览

```
┌─────────────┬───────────────────┬────────────────────┐
│  文件目录    │   🔍 搜索栏        │                    │
│  ├─📁 年报   ├───────────────────┤                    │
│  │  ☑ 2024  │   搜索结果列表      │   PDF 页面预览      │
│  │  ☑ 2025  │   • 命中片段 1      │   （高亮关键词）     │
│  ├─📁 季报   │   • 命中片段 2      │                    │
│  └─📁 数据   │                   │                    │
│  [建立索引]  │                   │                    │
└─────────────┴───────────────────┴────────────────────┘
```

---

## 🛠️ 技术栈

| 模块       | 技术                                       |
| ---------- | ------------------------------------------ |
| 桌面框架   | [pywebview](https://pywebview.flowrl.com/) |
| 前端       | 原生 HTML / CSS / JavaScript               |
| PDF 解析   | PyMuPDF (fitz)                             |
| Word 解析  | python-docx                                |
| Excel 解析 | openpyxl                                   |
| 后端       | Python 3.9+                                |

---

## 📦 安装

### 环境要求

- Python **3.9+**
- 操作系统：Windows / macOS / Linux

### 克隆与安装依赖

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
pip install -r requirements.txt
```

### requirements.txt 示例

```
pywebview>=4.4
PyMuPDF>=1.23
python-docx>=1.0
openpyxl>=3.1
```

---

## 🚀 快速开始

```bash
python app.py
```

启动后：

1. 点击 **📂** 选择目录
2. 在左侧文件列表勾选需要纳入索引的文件（支持按文件夹整体勾选）
3. 点击 **「建立索引」**
4. 在搜索栏输入关键词，回车开始检索
5. 点击搜索结果即可在右侧预览对应页面

---

## 📂 项目结构

```
.
├── app.py                  # 程序入口，启动 pywebview 窗口
├── api/
│   ├── __init__.py
│   ├── directory.py        # 目录扫描
│   ├── indexer.py          # 索引建立
│   ├── search.py           # 关键词搜索（精确 / 模糊）
│   └── renderer.py         # PDF 页面渲染
├── web/
│   └── index.html          # 前端界面（侧边栏 + 搜索 + 预览三栏布局）
├── requirements.txt
└── README.md
```

---

## ⚙️ 配置说明

### 自定义快捷关键词

打开 `web/index.html`，找到 `const data = { ... }`，按需修改各分组：

```javascript
const data = {
  highlight: ['商誉', '递延所得税', '研发费用'],
  common:    ['管理层讨论与分析', '关联交易'],
  bs:        ['货币资金', '应收账款', '存货'],
  is:        ['营业收入', '净利润'],
  cf:        ['经营活动产生的现金流量净额']
};
```

### 检索范围定制

在 `api/search.py` 中可调整 `fs` / `notes` 等 scope 对应的章节匹配规则。

---

## 🗺️ Roadmap

- [ ] 支持正则表达式搜索
- [ ] 搜索结果导出为 Excel
- [ ] 增量索引（仅重新解析变动文件）
- [ ] 多关键词组合检索（AND / OR / NOT）
- [ ] Word / Excel 内联预览
- [ ] 跨年度同口径数据自动对齐

---

## 🤝 贡献

欢迎提交 Issue 与 Pull Request。

1. Fork 本仓库
2. 新建分支 `git checkout -b feature/your-feature`
3. 提交修改 `git commit -m 'feat: add your feature'`
4. 推送分支 `git push origin feature/your-feature`
5. 提交 Pull Request

---

## 📄 License

本项目基于 [MIT License](LICENSE) 开源。

---

## 🙋 作者

**朝阳门吴彦祖**

如对本项目有任何建议，欢迎在 Issues 中交流。