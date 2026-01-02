

import cv2
import threading

camera_lock = threading.Lock()
cap = cv2.VideoCapture(r"C:\Users\v.hariharasudhan\Downloads\demo.mp4")  

cv2.setNumThreads(1)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

def get_frame():
    with camera_lock:
        ret, frame = cap.read()
        if not ret:
            return None
        return frame

