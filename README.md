# SplitDocx

Word 文档拆分工具 - 按一级标题拆分 DOCX 文档

## 功能

- 按一级标题 (# 标题) 拆分 Word 文档
- 转换为 Markdown 格式
- 文件命名：主标题-一级标题.docx / .md
- 打包成 ZIP 文件

## 使用方法

```bash
python3 split_word.py <input.docx> [output_dir]

# 示例
python3 split_word.py report.docx ./output
```

## 输出

- `主标题-一级标题.docx` - 拆分后的 Word 文档
- `主标题-一级标题.md` - 拆分后的 Markdown 文档
- `主标题_split.zip` - 打包的 ZIP 文件

## 依赖

- pandoc
- python3

## 安装依赖

```bash
pip install python-docx
```
