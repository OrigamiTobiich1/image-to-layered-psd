# Image to Layered PSD

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Codex skill for reconstructing reference images and AI-generated design graphics as editable, layered Photoshop documents.

[中文说明](README_CN.md) · 0.2.0

## What it does

The skill guides object-level reconstruction, native shape and text layers, background completion, reusable masters, and Photoshop-based quality checks. It supports architecture, landscape, graphic design, infographics and scientific illustrations. It is an instruction workflow, not a one-click converter or Photoshop plugin.

## Requirements and installation

Codex with user-level skill discovery and an accessible Photoshop installation are needed for Photoshop output. Automation depends on the installed Photoshop version and available interfaces. Download and extract the release ZIP, then copy its `image-to-layered-psd` directory into your user-level `.agents/skills/` directory. Do not overwrite an existing skill without reviewing it. Start a new Codex session.

Windows PowerShell, run beside the extracted directory:

```powershell
$dest = Join-Path $env:USERPROFILE ".agents\skills"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -Recurse -Path ".\image-to-layered-psd" -Destination $dest
```

Provide an image and ask: `Use $image-to-layered-psd to reconstruct this image as an editable PSD.`

## Status and limitations

This package contains a reconstruction workflow, templates and quality-assistance scripts, not a universal conversion script. Photoshop automation and output quality depend on the environment and reference; native text, vector editing and background completion must be verified on each output. Hidden photographic content cannot be recovered reliably. No public PNG/PSD comparison or layers screenshot is included yet: source rights and a reproducible demonstration must be established first. A synthetic Photoshop smoke test was performed; real projects still require individual verification.

## FAQ

**Does this automatically separate a flattened image?** No. Codex plans and reconstructs objects with available tools and Photoshop.

**What if Photoshop is unavailable?** The skill directs Codex to deliver available intermediate materials and disclose unverified results.

## Contributing

Issues and pull requests are welcome. Include environment versions, reproducible steps and only assets you have permission to share. Do not submit private project data or credentials.

## License

[MIT License](LICENSE) permits use, modification, distribution, and commercial use subject to its terms. It applies only to authorized project content.


# Adaptive image enhancement / 自适应图像高清化

The quality tools prepare a review reference before object planning. They measure image dimensions, edge contrast, Laplacian energy, JPEG grid artifacts and a noise proxy, then select 1×, 2× or 4×. Small images use tiled iterative back-projection, conditional median denoising and bounded unsharp edge restoration. Tiles are cached for resumption and the tile size adapts to available memory. A separately installed Real-ESRGAN ncnn Vulkan executable and matching model can optionally process photographs; neither weights nor executables are distributed here.

高清工具在对象规划前生成供人工核对的参考图：检测尺寸、边缘对比度、拉普拉斯能量、JPEG 网格和噪声指标，自动选择 1×、2× 或 4×。小图采用分块迭代残差回投、条件中值去噪与有界反锐化；依据可用内存调整分块并缓存已完成块。照片可选用自行安装的 Real-ESRGAN ncnn Vulkan 程序及匹配模型；本仓库不分发程序或权重。

| Mode / 模式 | Back-projection iterations / 回投次数 | Edge restoration / 锐化强度 |
|---|---:|---:|
| `fast` | 1 | 45% |
| `standard` | 4 | 80% |
| `ultra` | 8 | 120% |

These settings apply to CPU processing when upscaling is selected. Images selected for 1× are copied without restoration. GPU photo processing uses its own model and does not use these CPU settings. The restored reference may contain halos or inaccurate details: it is not ground truth, and cannot guarantee recovered text, geometry, colors or fine structure. Compare it with the untouched source and rebuild disputed elements. Coordinate planning and the final canvas use original pixels. Preserve the source color-managed master; the CPU reference is 8-bit RGB/RGBA and is not a replacement for HDR, CMYK or spot-color originals.

这些设置适用于选择放大的 CPU 流程；1× 图像直接复制，GPU 照片模型使用自身参数。修复参考可能出现光晕或不准确细节，不能保证恢复文字、几何、颜色或细节。须与未经修改的原图比较并重建有疑问的对象；规划坐标与最终画布使用原图像素。保留受色彩管理的原始母版：CPU 参考为 8 位 RGB/RGBA，不能替代 HDR、CMYK 或专色原图。

## Installation and usage / 安装与使用

Python 3.10+ and the dependencies below are required; Photoshop is required for the provided JSX workflow. Tesseract is optional for OCR and requires appropriate language data. Clone or download this repository into a Codex skill discovery directory, then start a new session. Install dependencies in your chosen environment:

需要 Python 3.10+ 及以下依赖；提供的 JSX 流程需要 Photoshop。OCR 可选安装 Tesseract 和相应语言包。将仓库克隆或下载到 Codex Skill 发现目录，安装依赖后开启新会话：

```powershell
python -m pip install -r scripts/requirements-quality.txt
python scripts/quality.py prepare input.png work/quality --mode standard --text --language eng
python scripts/trace-vector.py input.png work/outline.svg --threshold 128
python scripts/quality.py proof input.png work/quality --preview exported.png --regions regions.json
```

`regions.json` is a nonempty array like `[["label", [0, 0, 100, 80]]]` in original pixel coordinates. `trace-vector.py` traces dark pixels into an editable monochrome SVG path; it is a basic tracing aid, not semantic object recognition, curve fitting, or editable text. Review and reconstruct paths and text as native objects. `proof` generates 1×/2× source/reference/export comparisons; `accept-quality.py` checks recorded human judgments and hashes. Passing its checks does not replace Photoshop editing verification.

`regions.json` 为原图坐标数组，例如 `[["label", [0, 0, 100, 80]]]`。轮廓脚本将深色像素转为可编辑的单色 SVG 路径，只是基础描摹辅助，并非语义识别、曲线拟合或可编辑文字。须人工复核并重建原生路径和文字。`proof` 生成原图、参考、导出图的 1×/2× 对照；`accept-quality.py` 检查人工记录及文件哈希，不能代替 Photoshop 实际编辑验收。

For an existing, reviewed project-specific JSX, `scripts/run-quality.ps1` runs preparation, Photoshop assembly and proof generation in sequence. The JSX must explicitly use the source/reference and create the intended layers; the script is not an automatic image-to-PSD converter. See `SKILL.md` and `references/qa.md` for object plans, checkpoints, backend selection and final verification.

已有经过核对的项目 JSX 时，可用 `scripts/run-quality.ps1` 连续执行预处理、Photoshop 组装及证据图生成。JSX 必须自行使用原图和参考图并创建目标图层；该脚本并非自动图片转 PSD 转换器。对象清单、断点、后端及最终验收见 `SKILL.md` 和 `references/qa.md`。
