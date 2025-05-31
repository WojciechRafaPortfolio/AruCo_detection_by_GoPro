from concurrent.futures import ThreadPoolExecutor
from typing import List, Tuple
import cv2
import cv2.aruco as aruco

def create_small_marker_detector() -> cv2.aruco.ArucoDetector:
    dictionary = aruco.getPredefinedDictionary(aruco.DICT_4X4_1000)

    # TODO find optimal parameters

    parameters = aruco.DetectorParameters()
    parameters.adaptiveThreshWinSizeMin = 3
    parameters.adaptiveThreshWinSizeMax = 23
    parameters.adaptiveThreshWinSizeStep = 5
    parameters.adaptiveThreshConstant = 7

    parameters.minMarkerPerimeterRate = 0.01
    parameters.maxMarkerPerimeterRate = 4.0
    parameters.polygonalApproxAccuracyRate = 0.03
    parameters.minDistanceToBorder = 3
    parameters.minCornerDistanceRate = 0.05

    parameters.cornerRefinementMethod = aruco.CORNER_REFINE_SUBPIX
    parameters.cornerRefinementWinSize = 5
    parameters.cornerRefinementMaxIterations = 30
    parameters.cornerRefinementMinAccuracy = 0.1

    parameters.errorCorrectionRate = 0.6

    return aruco.ArucoDetector(dictionary, parameters)

def detect_markers_batch(frames: List) -> List[Tuple]:
    detector = create_small_marker_detector()

    def detect_single(frame):
        return detector.detectMarkers(frame)

    with ThreadPoolExecutor() as executor:
        futures = {i: executor.submit(detect_single, frame) for i, frame in enumerate(frames)}

    results = [futures[i].result() for i in sorted(futures.keys())]
    return results