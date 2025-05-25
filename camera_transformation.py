import cv2
import numpy as np
import math
# import pandas as pd

# temporary, as example
# camera_matrix = np.array([[633.853946, 0, 336.049577],
#                           [0, 631.745648, 252.354753],
#                           [0,  0,  1]])
# dist_coeffs =  np.zeros(5) # temporary, it should be np.array([k1, k2, p1, p2, k3])

# Class camera_internal_parametres:



# default
camera_matrix = np.array([[1, 0, 0],
                          [0, 1, 0],
                          [0,  0,  1]])
dist_coeffs =  np.zeros(5) # temporary, it should be np.array([k1, k2, p1, p2, k3])

def update_camera_internal_parameters(camera_name: str):
    camera_matrix = np.loadtxt("camera_matrices/{}.csv", delimiter=',')
    dist_coeffs = np.loadtxt("camera_distortion/{}.csv", delimiter=',')
    print("Camera internal parameters has been updated")

def transform_to_world(camera_pos, camera_rot, rvec, tvec):
    yaw, pitch, roll = [math.radians(a) for a in camera_rot]
    Rx = cv2.Rodrigues(np.array([pitch, 0, 0]))[0]
    Ry = cv2.Rodrigues(np.array([0, yaw, 0]))[0]
    Rz = cv2.Rodrigues(np.array([0, 0, roll]))[0]
    R_cam_world = Rz @ Ry @ Rx

    R_marker_cam, _ = cv2.Rodrigues(rvec)
    t_marker_cam = tvec.reshape(3, 1)

    marker_pos_world = R_cam_world @ t_marker_cam + np.array(camera_pos).reshape(3, 1)

    return marker_pos_world.flatten()