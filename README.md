# Video Sentiment & Transcript Analysis Pipeline

A multiprocessing pipeline that analyses a video's emotional content and spoken
content in parallel, then combines both into a single structured report —
pairing facial emotion detection (via DeepFace) with speech transcription
(via OpenAI Whisper).

## Overview

Given a video file, the pipeline:

1. Extracts frames at a fixed sampling rate and runs facial emotion analysis on each.
2. Extracts and (if needed) volume-boosts the audio track, then transcribes it.
3. Merges the emotion timeline and the cleaned transcript into a single JSON report.

Each stage runs as its own process, connected via `multiprocessing.Pipe`, so
frame extraction, audio extraction, expression analysis, and transcription
all happen concurrently rather than sequentially.

## Pipeline architecture
## Pipeline architecture

```mermaid
flowchart LR
    V[video file] --> VH[video_handler.py]
    V --> AH[audio_handler.py]
    VH --> EA[expression_analyser.py]
    AH --> SC["Scribe.py (Whisper)"]
    EA --> RG[report_gen.py]
    SC --> RG
    RG --> OUT[output_report.json]
```
## Files

| File | Responsibility |
|------|-----------------|
| `main.py` | Entry point. Wires up all pipes/processes and orchestrates the pipeline. |
| `video_handler.py` | Reads the video with OpenCV, samples every Nth frame, resizes it, and streams it (base64-encoded) down the pipe. |
| `audio_handler.py` | Extracts the audio track via `ffmpeg`, auto-detects low volume (`volumedetect`) and boosts it if needed, saves to a temp `.wav`. |
| `expression_analyser.py` | Consumes sampled frames, runs `DeepFace.analyze(..., actions=['emotion'])` on each, and collects per-frame results. |
| `Scribe.py` | Loads a Whisper model (`medium`) and transcribes the extracted audio file. |
| `report_gen.py` | Merges the emotion results and transcript, cleans/sentence-splits the transcript text, and writes the final `output_report.json`. |
| `data_serialiser.py` | Shared helpers: base64 encode/decode of OpenCV frames (for passing images through pipes), and safe JSON read/write (handles numpy types). |
| `utils.py` | Small shared utility — frame resizing/rescaling. |

## Requirements

- Python 3.9+
- [FFmpeg](https://ffmpeg.org/) installed and available on `PATH` (used for audio extraction/volume detection)
- Python packages:
opencv-python
numpy
deepface
openai-whisper
Install with:
```bash
pip install opencv-python numpy deepface openai-whisper
```

> **Note:** `deepface` and `whisper` will download model weights on first run — expect a delay and disk usage on the first execution.

## Usage

```bash
python main.py <path_to_video>
```

This produces `output_report.json` in the working directory, containing:

```json
{
  "formatted_transcript": "...",
  "emotion_summary": [
    {
      "frame": 0,
      "dominant_emotion": "neutral",
      "emotion_scores": { "angry": 0.1, "happy": 12.4, "...": "..." }
    }
  ]
}
```

## Design notes

- **Parallelism via multiprocessing, not threading** — frame extraction, audio
  extraction, and their respective analysis stages run as separate OS
  processes, communicating over `multiprocessing.Pipe`. This avoids the GIL
  bottleneck for CPU-heavy work like emotion inference and Whisper decoding.
- **Frames are base64-encoded JPEGs** when passed between processes (see
  `data_serialiser.py`), since raw multi-dimensional numpy arrays aren't
  cheaply shareable across `Pipe` in this setup.
- **Sentinel values (`None`)** are used to signal "end of stream" across
  every pipe, so downstream consumers know when to stop `recv()`-ing and
  finalize their output.
- **Frame skipping** (`skip_rate` in `video_handler.py`, default 5) trades
  temporal resolution for speed — only every 5th frame is analysed.

## Known limitations

- Temporary files (audio `.wav`, per-stage JSON/text results) are written via
  `tempfile` but not always cleaned up on every code path.
- Emotion analysis and transcription are decoupled from actual timestamps —
  frames are indexed by frame number, not by time-in-video, so aligning
  emotion and speech events precisely would need extra work.
- No CLI options for model size, sampling rate, or output path — these are
  currently hardcoded (e.g. Whisper `medium`, `skip_rate=5`).
