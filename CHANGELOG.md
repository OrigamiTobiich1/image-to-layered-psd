# Changelog

## 0.1.0 — early test

- Initial public packaging of the image reconstruction workflow, references and templates.
- Photoshop end-to-end testing of this package remains pending.

## 0.2.0 — adaptive quality workflow

- Add adaptive quality measurements, memory-aware cached tiled reference generation, CPU back-projection, conditional denoising, bounded edge restoration and fast/standard/ultra settings.
- Add optional external Real-ESRGAN photo backend, simple monochrome SVG tracing, proof sheets and recorded-review validation.
- Add Photoshop execution and quality orchestration scripts; semantic layer reconstruction and visual/editability review remain project-specific.
- Add synthetic input tests. Restoration cannot guarantee recovery of lost details; compare with the original and verify every PSD.
