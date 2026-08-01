import subprocess
import tempfile
import os
import re
import sys

def check_audio(video_path):  # Check mean volume of audio in the video
    audio = subprocess.run([
        "ffmpeg", 
        "-i", str(video_path), 
        "-af", "volumedetect", 
        "-vn",
        "-sn", 
        "-f", "null",
        "/dev/null" if not sys.platform.startswith("win") else "NUL"
    ],
    stderr=subprocess.PIPE, 
    stdout=subprocess.DEVNULL,
    text=True)

    mean_volume = None
    for line in audio.stderr.splitlines():
        if "mean_volume" in line:
            match = re.search(r"mean_volume:\s*(-?\d+\.?\d*) dB", line)
            if match:
                mean_volume = float(match.group(1))
                break

    return mean_volume


def extract_audio(video_path, pipe):
    mean_volume = check_audio(video_path)

    print(f"[INFO] Extracting audio from{video_path}")
    if mean_volume is not None and mean_volume < -20:
        print(f"[INFO] Low volume detected ({mean_volume} dB), boosting audio.")
        boost_filter = ["-af", "volume=5dB"]
    else:
        boost_filter = []

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio_file:
        temp_audio_path = temp_audio_file.name

    try:
        subprocess.run([
            "ffmpeg",
            "-y",  # Overwrite the temp file
            "-i", str(video_path),
            "-vn",
            "-acodec", "pcm_s16le",
            *boost_filter,
            temp_audio_path
        ], check=True)

        pipe.send(temp_audio_path)  # Send audio file path to the transcription process

    except Exception as e:
        print(f"[ERROR] Audio extraction failed: {e}")
        pipe.send(None)  # Send sentinel to indicate failure
    
    print(f"[INFO] Audio extraction finished.")
    finally:
        pipe.close()
