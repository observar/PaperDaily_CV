# Paper avaliable
All papers are downloaded from the internet .

-------------------------------------------------
## 综述
- Object Detection in 20 Years_A Survey
- Recent Advances in Deep Learning for Object Detection

## 批量下载脚本

使用 `download_papers.py` 可以根据 Excel 表格中的链接批量下载论文。表格的第二列需要包含下载地址，第一列的内容会被忽略。

```bash
python download_papers.py your_excel.xlsx --output downloads
```

默认会把文件保存到 `downloads/` 目录，使用 `--overwrite` 可覆盖已存在的文件。