# 扫描件 OCR 实战手册

> 来自《破境》对 71MB / 76 页纯扫描 PDF 的实测经验。仅在书籍无文字层时启用；有文字层直接提取，不要多此一举。

## 一、先判断文本类型

```python
import pymupdf, re
doc = pymupdf.open(pdf_path)
if doc.needs_pass and not doc.authenticate(""):
    raise RuntimeError("需要密码")
pages = len(doc)
text_len = sum(len(doc[i].get_text().strip()) for i in range(min(pages, 10)))
print("pages", pages, "text_len(sample)", text_len)
```
- `text_len > 500`：文字版，用 `get_text()` 直提；
- `text_len ≈ 0`：扫描件，走下面流程。注意部分 PDF 用空用户口令加密（AES-256），`authenticate("")` 即可读。

## 二、本地环境（Windows 实测可用）

```bash
python -m venv /tmp/ocr-venv
# 本机 PyPI 官方源可能极慢，用阿里云镜像
/tmp/ocr-venv/Scripts/python.exe -m pip install -i https://mirrors.aliyun.com/pypi/simple \
  pymupdf pillow rapidocr-onnxruntime
```

## 三、反色识别深色/黑底扫描页

《破境》源 PDF 为深色背景浅色字，直接 OCR 几乎全错；`ImageOps.invert` 反色后识别率显著提升。

```python
import pymupdf
from PIL import Image, ImageOps
from rapidocr_onnxruntime import RapidOCR

doc = pymupdf.open(pdf_path)
ocr = RapidOCR()
for pno in [3, 4, 5]:  # 先抽样 3 页验证识别质量
    pix = doc[pno - 1].get_pixmap(dpi=220)
    img = ImageOps.invert(Image.frombytes("RGB", [pix.width, pix.height], pix.samples))
    img.save(f"{out_dir}/inv-{pno:03d}.png")
    res, _ = ocr(f"{out_dir}/inv-{pno:03d}.png")
    for box, text, score in (res or []):
        print(f"{score:.2f}  {text}")
```

- 建议按 `y` 坐标排序并保留 `x/y/score`，便于按版面切分「原文区」与「解读区」；
- 抽样页识别满意后再批量跑全书；输出逐页 JSON（含行文本、坐标、置信度）留档，但**不进入公开仓库**。

## 四、校对与原文提取

1. 用目录页 OCR 结果建立「篇/章编号 → 标题 → 起始页」映射；
2. 按版面坐标定位原文区，剔除页眉、页脚、页码与水印；
3. 常见 OCR 误识别按上下文逐条校对（如「曰/日」「孰/敦」「圮/妃」、半角标点、断行截断）；
4. 硬规则：**原文逐字可核**，无法确认的字标「待核」并回看页面图像，绝不凭记忆补全；
5. 记录版权页/页脚声明，作为 `compliance.md` 体检输入。

## 五、性能与边界

- 73 页正文在普通笔记本上约数分钟；dpi 220 兼顾速度与识别率；
- 扫描件与 OCR 全文仅存本地临时目录，**严禁上传 GitHub 或打包进技能 zip**；
- 若 OCR 质量持续低于可用线，先调 dpi / 反色 / 分栏，再考虑换引擎，不要硬凑模型卡。

> © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
