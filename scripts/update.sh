#!/bin/sh
# Lấy video mới của mọi bộ giảng (nguồn khai báo trong data/courses.json), chép lời và dựng lại web.
# Dùng: sh scripts/update.sh   (chạy từ bất kỳ đâu; cần node và ffmpeg)
set -eu
cd "$(dirname "$0")/.."
YTDLP=".venv/bin/yt-dlp"
SOURCES=$(python3 -c 'import json; print(" ".join(c["nguon"] for c in json.load(open("data/courses.json"))))')

# 1. Metadata và phụ đề tiếng Việt gốc (file phụ đề đã có sẽ được bỏ qua).
"$YTDLP" --js-runtimes node --skip-download --no-write-playlist-metafiles \
  --write-info-json -o "infojson:data/meta/%(id)s" \
  --write-auto-subs --sub-langs vi-orig --sub-format json3 --no-overwrites -o "data/subs/%(id)s.%(ext)s" \
  --sleep-requests 1 --sleep-subtitles 3 "$@" $SOURCES
python3 scripts/videos.py

# 2. Video không có phụ đề tiếng Việt gốc thì tải âm thanh và chép bằng Whisper.
for id in $(python3 -c '
import json, pathlib
for course in json.load(open("data/courses.json")):
    for v in json.load(open("data/" + course["tep_video"])):
        if v["nguon_loi"] == "whisper" and not pathlib.Path("data/whisper", v["id"] + ".json").exists():
            print(v["id"])
'); do
  "$YTDLP" --js-runtimes node -f "140/251/bestaudio" -o "data/audio/%(id)s.%(ext)s" -- "$id"
  .venv/bin/python scripts/whisper_transcribe.py "$id"
done

# 3. Chép bù những đoạn phụ đề YouTube bỏ sót.
.venv/bin/python scripts/fill_gaps.py

# 4. Dựng lại bản chữ và web.
python3 scripts/build.py
