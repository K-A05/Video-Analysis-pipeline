import json
import base64
import cv2 as cv 
import numpy as np 

# fucntion to compress and encode images as basae64 data.
def encoder(frame):
    success, buffer = cv.imencode('.jpg',frame)
    if not success:
        print("[ERROR] could not encode frame")
        return None
    return base64.b64encode(buffer).decode('utf-8')

#function to decode base64 data back to openCV images:
def decode(encoded_str):
    frame = base64.b64decode(encoded_str)
    if not frame:
        print("[ERROR] could not decode frame")
        return None
    
    np_arr = np.frombuffer(frame, dtype=np.uint8)
    return cv.imdecode(np_arr, cv.IMREAD_COLOR)

# function to safely handle storing and processing json data
def secure_json_write(data, filepath):
        def convert(obj):
            if isinstance(obj, (np.integer, int)):
                return int(obj)
            elif isinstance(obj, (np.floating, float)):
                return float(obj)
            elif isinstance(obj, (np.ndarray,)):
                return obj.tolist()
            return str(obj)

        with open(filepath, 'w') as f:
            json.dump(data, f, default=convert, indent=4)

# function to load json
def load_json(filepath):
    with open(filepath, 'r') as file:
        return json.load(file)


