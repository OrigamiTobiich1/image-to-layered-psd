# Image to Layered PSD / 图片转可编辑 PSD

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

这是一个 Codex 可复用工作流 Skill（指令型），不是 Photoshop 插件或一键自动分层程序。需要 Codex 在实际可访问 Photoshop 的环境里执行重建；不同环境的自动化能力可能不同。

## 安装（Windows）

把整个 `image-to-layered-psd` 目录复制到用户级 `%USERPROFILE%\.agents\skills\`，或当前项目的 `.agents\skills\`。目录最终应为 `...\skills\image-to-layered-psd\SKILL.md`。在新的 Codex 会话中检查 Skill 是否被发现；不同版本的配置以本机 Codex 为准。

如果使用 PowerShell，可在解压后的目录旁执行：

```powershell
$dest = Join-Path $env:USERPROFILE '.agents\skills'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -Recurse -Path '.\image-to-layered-psd' -Destination $dest
```

已有同名 Skill 时先备份，避免覆盖。无需修改 Photoshop 网络或安全设置。

## 调用示例

上传图片，或告诉 Codex 文件路径，输入：

> 使用 $image-to-layered-psd，把参考图重建成真正可编辑的 PSD。严格复刻，所有独立元素可移动，文字可编辑，底图完整，输出 PSD、PNG 和验收报告。

系列图纸：

> 使用 $image-to-layered-psd，复用上一张 PSD 的底板、植物和内部道路，只重建当前参考图的策略层。

先审图：

> 使用 $image-to-layered-psd，先输出 PNG 校验稿，我确认后再制作 PSD。

## 文件说明

- SKILL.md：触发描述与主工作流。
- references/：对象重建标准、质量验收。
- templates/：图层规划与验收报告模板。

本包不包含 Photoshop、字体、第三方自动化插件或已验证的通用转换脚本；Codex 需要针对具体参考图生成并执行重建代码。当前包仅做结构检查，尚未在用户本机 Photoshop 中验证。

## 开源许可证

本项目经授权的原创内容采用 [MIT 许可证](LICENSE)，允许免费使用、修改、分发和商业使用，但须遵守许可证条款。



高清化模块、安装方法与 fast / standard / ultra 模式的中英双语说明请参阅 [README](README.md#adaptive-image-enhancement--自适应图像高清化)。高清参考需要与原图对照；基础描摹不等于自动语义分层。
