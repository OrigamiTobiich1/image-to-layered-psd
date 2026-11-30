# 依赖和后端

首选已安装的 Photoshop 和 Windows COM；脚本通过 Photoshop 的 DoJavaScriptFile 执行 JSX。运行 smoke.jsx 需复制到工作目录，避免向技能安装目录写入。权限被拒时先检查具体错误，再按环境权限机制申请运行。若 COM 不可用，按当前 Photoshop 版本验证其他 JSX 启动接口；不可假设存在。独立 PSD 库须实际测试图层类型、导出及重开能力；通常不能保证原生文字或形状，限制必须记录。不要为安装依赖修改系统 Python；依照项目规则使用项目环境和缓存。

scripts/inspect-psd.jsx 只记录画布和层级信息，调用者需在脚本前设置 PSD_PATH 与 REPORT_PATH；它不检测图层是否有独立像素、文字是否可修改、外观是否准确或底图是否完整，不能作为自动 PASS 门禁。

质量模块的必需依赖见 scripts/requirements-quality.txt。先探测已有解释器能否导入 PIL、numpy；缺少时在项目虚拟环境中用 pip install -r 安装。Tesseract 与对应语言包为可选 OCR，Real-ESRGAN ncnn Vulkan 与本地模型为可选照片后端。无可用模型时采用 CPU 残差回投，记录恢复能力边界。不要自动下载未经确认来源的模型。
