from concurrent.futures import ThreadPoolExecutor
from typing import List, Tuple
import cv2

def detect_markers_batch(frames: List, detector: cv2.aruco.ArucoDetector) -> List[Tuple]:
    def detect_single(frame):
        return detector.detectMarkers(frame)

    with ThreadPoolExecutor() as executor:
        futures = {i: executor.submit(detect_single, frame) for i, frame in enumerate(frames)}

    results = [futures[i].result() for i in sorted(futures.keys())]
    return results
