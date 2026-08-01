import whisper
import os
import tempfile

def transcribe(pipe, result_pipe):
    model = whisper.load_model("medium")

    while True:
        audio_path = pipe.recv()
        if audio_path is None:
            break

        try:
            print(f"[INFO] Transcribing audio: {audio_path}")
            result = model.transcribe(audio_path)
            text = result["text"]

            with tempfile.NamedTemporaryFile(mode='w+', suffix='.txt', delete=False) as temp_file:
                temp_file.write(text)
                temp_path = temp_file.name

            result_pipe.send(temp_path)
            print(f"[INFO] Transcription written to {temp_path} and sent.")

        except Exception as e:
            print(f"[ERROR] Transcription failed for {audio_path}: {e}")
        finally:
            try:
                os.remove(audio_path)
            except:
                pass

    result_pipe.send(None)
    print(f"[INFO] Transcription finished!")
    result_pipe.close()
