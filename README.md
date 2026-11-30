# Image to Layered PSD

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Codex skill for reconstructing reference images and AI-generated design graphics as editable, layered Photoshop documents.

[中文说明](README_CN.md) · Early test release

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

This package contains instructions and templates, not a universal conversion script. Photoshop automation and output quality depend on the environment and reference; native text, vector editing and background completion must be verified on each output. Hidden photographic content cannot be recovered reliably. No public PNG/PSD comparison or layers screenshot is included yet: source rights and a reproducible demonstration must be established first. Photoshop end-to-end testing of this release is pending.

## FAQ

**Does this automatically separate a flattened image?** No. Codex plans and reconstructs objects with available tools and Photoshop.

**What if Photoshop is unavailable?** The skill directs Codex to deliver available intermediate materials and disclose unverified results.

## Contributing

Issues and pull requests are welcome. Include environment versions, reproducible steps and only assets you have permission to share. Do not submit private project data or credentials.

## License

[MIT License](LICENSE) permits use, modification, distribution, and commercial use subject to its terms. It applies only to authorized project content.



