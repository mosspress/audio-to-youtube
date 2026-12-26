# Audio to YouTube

Takes an audio file (in WAV, MP3, or most other formats) and a title and converts them to an MP4 video to share on platforms like YouTube.

For the full hardware and software workflow behind this script, see [mosspress.net/audio-to-youtube](https://mosspress.net/audio-to-youtube).

## Requirements
- `ffmpeg` version 7.1 or later. See [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)
- If using the Python script:
  - Python version 3.8 or later. See [https://www.python.org/downloads/](https://www.python.org/downloads/)
  - No third-party libraries are used, no `pip install` required
  - On Windows, the embeddable version of Python is sufficient
  - An internet connection, so the script can reach the free [DummyImage.com](https://dummyimage.com) API 

## What the script does
1. Converts your title text to a 1920x1080 pixel title card displayed for the duration of the video.
2. Cleans the audio using `ffmpeg`.
3. Combines image and audio using `ffmpeg` into a H.264/AAC `.mp4` file.
4. Deletes the downloaded cover image and processed audio files from previous steps.

## Usage

### Using Python script

```bash
python3 audio_to_youtube.py <path/to/audio/file> <title>
```

For example:
```bash
python3 audio_to_youtube.py my_track.wav "My Title"
```

The above generates a `my_title.mp4` file in the same directory as the script.

On Windows, use `python` instead of `python3`.

---

### Using only `ffmpeg` without Python

#### 1. Process the input audio file

Example:

```bash
ffmpeg -y -i my_track.wav \
  -af "highpass=f=80,equalizer=f=3000:t=q:w=1.5:g=2,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=in:st=0:d=1.5,areverse,afade=t=in:st=0:d=2.5,areverse" \
  -ar 44100 clean_audio.wav
```

The above takes an input audio file, `my_track.wav` and creates a temporary output audio file, `clean_audio.wav`. 

The input file does not have to be in WAV format.

#### 2. Combine the processed audio file and a cover image to create an MP4 video file

Example:

```bash
ffmpeg -y -loop 1 -framerate 10 -i cover.png -i clean_audio.wav \
  -map 0:v:0 -map 1:a:0 \
  -c:v libx264 -tune stillimage -rc-lookahead 0 -pix_fmt yuv420p \
  -c:a aac -b:a 256k -ar 44100 \
  -shortest -shortest_buf_duration 0.05 \
  output.mp4
```

The above takes the `clean_audio.wav` temporary file from the previous step and a 1920x1080 PNG cover image `cover.png` to use as the visual and creates the output video file, `output.mp4`.

## Audio processing performed

Whether using the Python script or only `ffmpeg`, the input audio is processed as follows:

- trims silence from the start and end
- cuts low-end noise below 80 Hz
- adds a mild presence boost
- normalizes loudness to `-16 LUFS`
- applies short fades in and out

---

*Built by [Moss Press](https://mosspress.net).*
