import cv2 as cv 
from deepface import DeepFace
from data_serialiser import decode, secure_json_write
import tempfile
import os

def analyse_expression(pipe, result_pipe):
    all_results = []

    while True:
        data = pipe.recv()
        if data is None:
            break

        frame_count, encode_frame = data
        frame = decode(encode_frame)

        if frame is None:
            print(f"[WARN] frame {frame_count} could not be decoded, skipping frame")
            continue

        try: 
            result = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
            if not isinstance(result, list):
                result = [result]
            
            for res in result:
                res["frame"] = frame_count
                all_results.append(res)
                print(f"[INFO] Frame {frame_count}: {res['dominant_emotion']}")
        except Exception as e:
            print(f"[WARN] Frame {frame_count} skipped due to error: {e}")

    try:
        with tempfile.NamedTemporaryFile(mode='w+', suffix='.json', delete=False) as temp_file:
            secure_json_write(all_results, temp_file.name)
            result_path = temp_file.name 
            print(f"[INFO] Expression analysis results written to {result_path}")
            result_pipe.send(result_path)
    
    finally:
        result_pipe.close()
