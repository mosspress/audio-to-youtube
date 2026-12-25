import http.client
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path


# =====================================================================
# CONFIGURATION
# =====================================================================
BASE_DIR = Path(__file__).parent

# DummyImage.com Cover Settings
BG_HEX = "ffffff" # white background
FG_HEX = "000000" # black foreground

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        " (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    )
}


def download_cover_image(title: str, output_image: Path) -> None:
    host = "dummyimage.com"
    encoded_title = urllib.parse.quote_plus(title)
    path = f"/1920x1080/{BG_HEX}/{FG_HEX}.png&text={encoded_title}"

    conn = http.client.HTTPSConnection(host)
    conn.request("GET", path, headers=HEADERS)
    response = conn.getresponse()

    if response.status != 200:
        sys.exit(f"Cover image (dummyimage.com) error: {response.status} {response.reason}")

    output_image.write_bytes(response.read())
    conn.close()

def process_audio(input_audio: Path, output_audio: Path) -> None:
    audio_filter = (
        "highpass=f=80,"
        "equalizer=f=3000:t=q:w=1.5:g=2,"
        "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-45dB,"
        "areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-45dB,areverse,"
        "loudnorm=I=-16:TP=-1.5:LRA=11,"
        "afade=t=in:st=0:d=1.5,"
        "areverse,afade=t=in:st=0:d=2.5,areverse"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(input_audio),
        "-af", audio_filter,
        "-ar", "44100",
        str(output_audio),
    ]
    subprocess.run(cmd, check=True)

def build_video(image_path: Path, audio_path: Path, output_video: Path) -> None:
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-framerate", "10",
        "-i", str(image_path),
        "-i", str(audio_path),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-rc-lookahead", "0",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "256k",
        "-ar", "44100",
        "-shortest",
        "-shortest_buf_duration", "0.05",
        str(output_video),
    ]
    subprocess.run(cmd, check=True)

def to_snake_case(text: str):
    # e.g. "HTTPResponse" → "HTTP_Response"
    s = re.sub('([A-Z]+)([A-Z][a-z])', r'\1_\2', text)

    # e.g., "userId" → "user_Id"
    s = re.sub('([a-z0-9])([A-Z])', r'\1_\2', s)

    # Replace spaces/hyphens with underscores, lowercase everything
    return re.sub(r'[\s\-]+', '_', s).lower()

def main() -> None:
    if len(sys.argv) < 3:
        sys.exit("Usage: python3 audio_to_youtube.py <path_to_audio_file> <title>")

    raw_audio = Path(sys.argv[1]).resolve()
    if not raw_audio.exists():
        sys.exit(f"Audio file not found: {raw_audio}")

    title = sys.argv[2]

    clean_audio = BASE_DIR / "temp_clean.wav"
    cover_image = BASE_DIR / "temp_cover.png"
    final_video = BASE_DIR / f"{to_snake_case(title)}.mp4"

    try:
        download_cover_image(title, cover_image)
        process_audio(raw_audio, clean_audio)
        build_video(cover_image, clean_audio, final_video)
        print(f"Video file is ready for upload to YouTube: {final_video}")

    finally:
        for tmp in (clean_audio, cover_image):
            if tmp.exists():
                tmp.unlink()

if __name__ == "__main__":
    main()
