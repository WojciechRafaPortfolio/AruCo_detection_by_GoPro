from concurrent.futures import ThreadPoolExecutor
from typing import List, Tuple
import cv2
import cv2.aruco as aruco

def create_small_marker_detector() -> cv2.aruco.ArucoDetector:
    dictionary = aruco.getPredefinedDictionary(aruco.DICT_4X4_1000)

    # TODO find optimal parameters

    parameters = aruco.DetectorParameters()

    # Adaptive thresholding window parameters for binarization
    parameters.adaptiveThreshWinSizeMin = 3  # Minimum window size for adaptive thresholding
    parameters.adaptiveThreshWinSizeMax = 23  # Maximum window size for adaptive thresholding
    parameters.adaptiveThreshWinSizeStep = 5  # Step size between window sizes
    parameters.adaptiveThreshConstant = 7  # Constant subtracted from the mean in adaptive thresholding

    # Marker size filtering based on perimeter
    parameters.minMarkerPerimeterRate = 0.02  # Minimum marker perimeter relative to image size
    parameters.maxMarkerPerimeterRate = 4.0  # Maximum marker perimeter relative to image size

    # Accuracy of polygonal approximation of the marker contour
    parameters.polygonalApproxAccuracyRate = 0.03  # Smaller values = tighter fit

    # Minimum distance from marker to image border (in pixels)
    parameters.minDistanceToBorder = 3

    # Minimum normalized distance between corners of detected markers
    parameters.minCornerDistanceRate = 0.05  # Helps prevent detecting overlapping or very close markers

    # Corner refinement using sub-pixel accuracy
    parameters.cornerRefinementMethod = aruco.CORNER_REFINE_SUBPIX  # Use sub-pixel refinement
    parameters.cornerRefinementWinSize = 5  # Window size for corner refinement
    parameters.cornerRefinementMaxIterations = 30  # Maximum iterations for corner refinement
    parameters.cornerRefinementMinAccuracy = 0.1  # Stop if corner position changes less than this

    # Error correction parameter
    parameters.errorCorrectionRate = 0.4  # Higher values tolerate more bit errors in marker IDs

    parameters = aruco.DetectorParameters()

    return aruco.ArucoDetector(dictionary, parameters)

def detect_markers_batch(frames: List) -> List[Tuple]:
    detector = create_small_marker_detector()

    def detect_single(frame):
        return detector.detectMarkers(frame)

    with ThreadPoolExecutor() as executor:
        futures = {i: executor.submit(detect_single, frame) for i, frame in enumerate(frames)}

    results = [futures[i].result() for i in sorted(futures.keys())]
    return results