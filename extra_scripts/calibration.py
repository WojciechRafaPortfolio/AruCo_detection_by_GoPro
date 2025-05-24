import numpy as np
import cv2
import glob
import pandas as pd
import os

# termination criteria
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

p_x = 6 # number of corners, number of filds = number of corners + 1
p_y = 8
camera_name = "GoPro_11Black"
display_points: bool = False
display_size = (450, 250)
display_time = 1
square_size = 25.0 # mm
# square_size = 1

images_folder = "../big_files/Calibration_images"

matrices_folder = "../camera_matrices"
distortion_folder = "../camera_distortion"

# prepare object points, like (0,0,0), (1,0,0), (2,0,0) ....,(p_x,5,0)
objp = np.zeros((p_x*p_y,3), np.float32)
objp[:, :2] = np.mgrid[0:p_x, 0:p_y].T.reshape(-1,2)

objp *= square_size

# Arrays to store object points and image points from all the images.
objpoints = [] # 3d point in real world space
imgpoints = [] # 2d points in image plane.

images = glob.glob(images_folder + '/{}/*.png'.format(camera_name), recursive=True)
# cameras_matrix_folder = "Internal_camera_matrices"
# distortion_folder = "Distortion_vectors"
# result_by_device_folder = "Result_by_device"
# by_device_matrix_name = "Camera_internal_parameters"

idx_list = []

h:int = -1
w:int = -1

def show_progress(current, total, bar_length=40):
    progress = current / total
    bar = "#" * int(progress * bar_length) + "-" * (bar_length - int(progress * bar_length))
    print(f"\r[{bar}] {progress * 100:.2f}%", end="")

for idx, fname in enumerate(images):
    img = cv2.imread(fname)

    if (h, w) != img.shape[:2] and (h != -1 or w != -1):
        raise RuntimeError("Image have different sizes")
    h, w = img.shape[:2]

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # cv2.imwrite("output.png", gray)

    # Find the chess board corners
    found_chess, corners = cv2.findChessboardCorners(gray, (p_x, p_y), None)

    show_progress(idx, len(images))
    # If found, add object points, image points (after refining them)
    if found_chess:
        objpoints.append(objp)

        corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
        imgpoints.append(corners2)

        if display_points:
            cv2.drawChessboardCorners(gray, (p_y, p_x), corners2, found_chess)
            resized_gray_frame = cv2.resize(gray, display_size, interpolation=cv2.INTER_AREA)
            cv2.imshow('img', resized_gray_frame)
            cv2.waitKey(display_time)
    else:
        if display_points:
            resized_gray_frame = cv2.resize(gray, display_size, interpolation=cv2.INTER_AREA)
            cv2.imshow('img', resized_gray_frame)
            cv2.waitKey(display_time)

        print("Chess wasn't found in image ", fname)
    cv2.destroyAllWindows()

ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, (w, h), None, None)

print(f"\nŚredni błąd reprojekcji: {ret}")

newcameramtx, roi = cv2.getOptimalNewCameraMatrix(mtx, dist, (w, h), 1, (w, h))
cv2.destroyAllWindows()

np.save(matrices_folder + "/{}_matrix.npy".format(camera_name), newcameramtx)
pd.DataFrame(newcameramtx).to_excel(matrices_folder + "/{}_matrix.xlsx".format(camera_name), index=False, header=False)
np.savetxt(matrices_folder + "/{}_matrix.csv".format(camera_name), newcameramtx, delimiter=',', fmt='%f')

# np.savetxt(result_by_device_folder + "/" + camera_name + "/{}.csv".format(by_device_matrix_name), newcameramtx, delimiter=',', fmt='%f')

np.save(distortion_folder + "/{}_distortion.npy".format(camera_name), dist)
pd.DataFrame(dist).to_excel(distortion_folder + "/{}_distortion.xlsx".format(camera_name), index=False, header=False)
np.savetxt(distortion_folder + "/{}_distortion.csv".format(camera_name), dist, delimiter=',', fmt='%f')
pass
