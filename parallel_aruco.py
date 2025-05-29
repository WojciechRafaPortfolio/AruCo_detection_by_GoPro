from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Tuple, List, Optional, Any, Sequence
import numpy as np
import cv2.aruco as aruco
import progress_bar

def detect_aruco_in_frame(idx: int, frame: np.ndarray, detector: aruco.ArucoDetector):
    corners, ids, _ = detector.detectMarkers(frame)
    return idx, corners, ids


def run_parallel_aruco_detection(
        frames: List[np.ndarray],
        detector: aruco.ArucoDetector,
        is_progres_bar: bool = True,
    ) -> Dict[int, Tuple[Optional[np.ndarray], Optional[np.ndarray]]]:

    detection_results: Dict[int, Tuple[Optional[np.ndarray], Optional[np.ndarray]]] = {}

    print("Rozpoczynanie wielowątkowej detekcji ArUco...")

    # pb_parallel_aruco = progress_bar.ProgressBar(bg_color=(250, 250, 0))

    with ThreadPoolExecutor() as executor:
        futures = [executor.submit(detect_aruco_in_frame, idx, frame, detector)
                   for idx, frame in enumerate(frames)]
        for i, future in enumerate(as_completed(futures)):
            idx, corners, ids = future.result()
            detection_results[idx] = (corners, ids)

            # if is_progres_bar:
            #     pb_parallel_aruco.update(i / len(futures))
            #     pb_parallel_aruco.show('Process 2 - aruco_detection')

    print("Zakończono detekcję ArUco.")
    return detection_results