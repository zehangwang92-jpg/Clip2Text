# Clip2Text

[English](README.md) · [输出示例](examples/demo.md) · [MIT 许可](LICENSE)

在 Apple 芯片 Mac 上将本地视频、音频、图片或文章转成可搜索的 Markdown 笔记。语音转写和画面文字分栏保存，附时间点和个人笔记区。无需账号、API Key 或大语言模型，不生成摘要。

## 快速开始

1. 准备 Xcode 命令行工具。未安装时，在终端执行 `xcode-select --install`，完成系统安装提示。
2. 处理音视频还需要 [Homebrew](https://brew.sh/)，安装后执行 `brew install uv ffmpeg`。只导入文字和图片可跳过这一步。
3. [下载源代码 ZIP](https://github.com/zehangwang92-jpg/Clip2Text/archive/refs/heads/main.zip) 并解压，双击 **Clip2Text.command**。启动器会打开终端并弹出文件选择窗口。
4. 选择素材，再选择保存目录。使用 Obsidian 时，直接选库内文件夹即可。可以先试试 [study.txt](examples/study.txt)。同名文件会自动编号，已有笔记不会被覆盖。

若系统拦截下载的脚本，可检查源码后从项目目录使用命令行。以下命令分别演示导入文章、图片和视频。

```sh
/usr/bin/python3 -m clip2text examples/study.txt
/usr/bin/python3 -m clip2text slide.png -o output
uv run --no-project --python 3.13 --with mlx-whisper==0.4.3 python -m clip2text lesson.mp4 --language zh --frames 20 -o output
```

## 处理范围

- 视频使用 FFmpeg 提取声音，Whisper 生成语音转写。默认均匀抽取最多 12 帧，最多可设 60 帧。传入 `--frames 0` 可关闭画面识别。无声视频可单独提取画面文字。
- 图像通过 Apple Vision 识别简体中文和英文。相邻相同画面文字会合并，快速闪过的字幕可能遗漏。
- 文章支持 UTF-8 的 TXT 和 Markdown，按纯文本放进代码块。仅接收本地文件，不读取平台账户或抓取网页。
- 命令行支持多个文件。默认写到当前目录的 output 文件夹。空结果不生成笔记。识别时间点以分和秒表示，专业术语和数字请回看原始素材。

## 隐私与离线使用

首次运行音视频转换可能联网下载 Python、依赖和 [Whisper Small 权重](https://huggingface.co/mlx-community/whisper-small-mlx)。首次启动 Vision 也可能较慢。预先装好依赖后，可用 `--model 本地目录` 指定 MLX 格式的模型，启动器可通过环境变量 `CLIP2TEXT_MODEL` 指定。程序不上传素材，云盘或 Obsidian 同步由你的设置决定。

请仅处理有权使用的素材。仓库代码采用 MIT 许可，第三方依赖和权重各有自己的许可。详见 [英文说明](README.md)、[贡献指南](CONTRIBUTING.md) 与 [安全说明](SECURITY.md)。
