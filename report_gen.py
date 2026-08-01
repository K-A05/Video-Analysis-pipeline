import json
import re
from data_serialiser import decode

def clean_transcript(raw_text):
    # Simple sentence boundary detection (you can use nltk for better parsing)
    sentences = re.split(r'(?<=[.!?])\s+', raw_text.strip())
    return "\n".join(sentences)

def extract_dominant_emotions(emotion_data):
    summary = []
    for entry in emotion_data:
        summary.append({
            "frame": entry.get("frame"),
            "dominant_emotion": entry.get("dominant_emotion"),
            "emotion_scores": {k: float(v) for k, v in entry.get("emotion", {}).items()}
        })
    return summary

def generate_report(expression_pipe, transcript_pipe):
    emotion_file_path = expression_pipe.recv()
    transcript_file_path = transcript_pipe.recv()

    if emotion_file_path is None or transcript_file_path is None:
        print("[ERROR] Received empty data for report generation.")
        return None

    # Load emotions from the file
    try:
        with open(emotion_file_path, "r") as f:
            emotions = json.load(f)
    except Exception as e:
        print(f"[ERROR] Failed to read emotion data: {e}")
        return None

    # Load transcript from file
    try:
        with open(transcript_file_path, "r") as t:
            transcript_text = t.read()
    except Exception as e:
        print(f"[ERROR] Failed to read transcription: {e}")
        return None

    expression_pipe.close()
    transcript_pipe.close()

    report = {
        "formatted_transcript": clean_transcript(transcript_text),
        "emotion_summary": extract_dominant_emotions(emotions)
    }

    output_path = "output_report.json"
    with open(output_path, "w") as f:
        json.dump(report, f, indent=4)
    print(f"[INFO] Report generated at {output_path}")

    return report
