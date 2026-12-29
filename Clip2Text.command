#!/bin/zsh
set -eu
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "${0:A:h}"
source_file=$(/usr/bin/osascript -e 'POSIX path of (choose file with prompt "Clip2Text · Select a file / 选择素材")')
dest=$(/usr/bin/osascript -e 'POSIX path of (choose folder with prompt "Markdown output / 选择笔记目录")')
case "${source_file:l}" in
  *.txt|*.md|*.png|*.jpg|*.jpeg|*.heic|*.tif|*.tiff)
    /usr/bin/python3 -m clip2text -o "$dest" -- "$source_file"
    ;;
  *)
    if ! command -v uv >/dev/null || ! command -v ffmpeg >/dev/null; then
        echo "Install uv and FFmpeg first. See README.md / 请先按说明安装 uv 和 FFmpeg。"
        exit 1
    fi
    uv run --no-project --python 3.13 --with mlx-whisper==0.4.3 python -m clip2text -o "$dest" -- "$source_file"
    ;;
esac
open "$dest"
