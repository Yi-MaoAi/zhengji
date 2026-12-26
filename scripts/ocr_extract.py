# © 2026 KouZiQiang · Zhengji Community License v1.0 · 非商用免费，商用需书面授权 <lyxiaokou@126.com>
"""扫描 PDF 逐页 OCR 增强脚本（可选；需本地安装 pymupdf / pillow / rapidocr-onnxruntime）。

输出逐页 JSON 与 PNG 到 --out（仅本地临时目录，严禁上传公开仓库）。
用法：python scripts/ocr_extract.py --pdf book.pdf --out ./ocr-tmp [--pages 3-10] [--dpi 220] [--no-invert]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def load_ocr_engine():
    try:
        import pymupdf  # noqa: F401
        from PIL import Image, ImageOps  # noqa: F401
        from rapidocr_onnxruntime import RapidOCR
    except ImportError as exc:
        raise RuntimeError(
            "缺少 OCR 依赖，请先安装：\n"
            "  python -m pip install -i https://mirrors.aliyun.com/pypi/simple "
            "pymupdf pillow rapidocr-onnxruntime"
        ) from exc
    return pymupdf, Image, ImageOps, RapidOCR


def parse_pages(spec: str | None, total: int) -> list[int]:
    if not spec:
        return list(range(1, total + 1))
    result: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            result.extend(range(int(a), int(b) + 1))
        else:
            result.append(int(part))
    return [p for p in dict.fromkeys(result) if 1 <= p <= total]


def run(pdf: Path, out: Path, pages: str | None = None, dpi: int = 220, invert: bool = True) -> dict:
    pymupdf, Image, ImageOps, RapidOCR = load_ocr_engine()
    out.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(pdf))
    if doc.needs_pass and not doc.authenticate(""):
        raise RuntimeError("PDF 需要密码，请先解除或提供可读副本")
    ocr = RapidOCR()
    targets = parse_pages(pages, len(doc))
    summary = {"pdf": pdf.name, "total_pages": len(doc), "processed": [], "text_len_sample": 0}
    for pno in targets:
        pix = doc[pno - 1].get_pixmap(dpi=dpi)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        if invert:
            img = ImageOps.invert(img)
        img_path = out / f"page-{pno:03d}.png"
        img.save(str(img_path))
        res, _ = ocr(str(img_path))
        lines = []
        for box, text, score in (res or []):
            xs = [pt[0] for pt in box]
            ys = [pt[1] for pt in box]
            lines.append({
                "x": round(min(xs)),
                "y": round(min(ys)),
                "score": round(float(score), 3),
                "text": text,
            })
        lines.sort(key=lambda r: (r["y"], r["x"]))
        (out / f"page-{pno:03d}.json").write_text(
            json.dumps({"page": pno, "lines": lines}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        summary["processed"].append(pno)
        if len(summary["processed"]) <= 5:
            summary["text_len_sample"] += sum(len(l["text"]) for l in lines)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="扫描 PDF 逐页 OCR")
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--pages", default=None, help="如 3-10 或 3,4,7；默认全部")
    parser.add_argument("--dpi", type=int, default=220)
    parser.add_argument("--no-invert", action="store_true", help="浅底深字时关闭反色")
    args = parser.parse_args()
    try:
        summary = run(Path(args.pdf), Path(args.out), args.pages, args.dpi, not args.no_invert)
    except RuntimeError as exc:
        print("ERROR:", exc, file=sys.stderr)
        return 2
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
