import cv2 as cv
from utils import rescale
from data_serialiser import encoder

def extract_frames(pipe, video_path, resize_dim=(640, 360), skip_rate=5):
    cap = cv.VideoCapture(video_path)
    frame_count = 0

    if not cap.isOpened():
        print("[ERROR] Could not open video.")
        pipe.send(None) # Close pipe if there is an error in reading the capture.
        pipe.close()
        return

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("[INFO] No more frames to read.")
                break

            if frame_count % skip_rate == 0:
                resized = rescale(frame, *resize_dim)
                compressed = encoder(resized)
                pipe.send((frame_count, compressed))

            frame_count += 1

    except Exception as e:
        print(f"[ERROR] Exception during frame extraction: {e}")

    finally:
        pipe.send(None)  # Sentinel to signal end of frames
        pipe.close()
        cap.release()

