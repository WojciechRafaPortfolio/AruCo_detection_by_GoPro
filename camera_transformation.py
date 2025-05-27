import cv2
import numpy as np
import math
import pandas as pd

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

class CoordinatesGPS:
    def __init__(self, data_file_df, data_limit_df):
        self.init_latitude = data_file_df.loc[data_file_df["name"] == "init_latitude", "value"].values[0]
        self.init_longitude = data_file_df.loc[data_file_df["name"] == "init_longitude", "value"].values[0]

        if self.init_latitude < data_limit_df.loc["GPS_latitude", "min"] or self.init_latitude > data_limit_df.loc["GPS_latitude", "max"]:
            raise Exception('Init latitude is not in range')

        if self.init_longitude < data_limit_df.loc["GPS_longitude", "min"] or self.init_longitude > data_limit_df.loc["GPS_longitude", "max"]:
            raise Exception('Init latitude is not in range')

        self.convertion_ratio_latitude = 111132954  # in mm
        self.convertion_ratio_longitude = 111412840 * math.cos(self.init_longitude) # in mm


    def coordinates_to_cartesian_mm(self, latitude, longitude):
        return (latitude * (latitude - self.init_latitude),
                longitude * (longitude - self.init_longitude))

    def cartesian_mm_to_coordinates(self, pos_x, pos_y):
        return (pos_x / self.convertion_ratio_latitude + self.init_latitude,
                pos_y / self.convertion_ratio_longitude + self.init_longitude)

def quaternion_to_euler(quaterion): #made by chatgpt, wasn't verified
    (w, x, y, z) = quaterion
    # Roll (x-axis rotation)
    sinr_cosp = 2 * (w * x + y * z)
    cosr_cosp = 1 - 2 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)

    # Pitch (y-axis rotation)
    sinp = 2 * (w * y - z * x)
    if abs(sinp) >= 1:
        pitch = math.copysign(math.pi / 2, sinp)  # Gimbal lock
    else:
        pitch = math.asin(sinp)

    # Yaw (z-axis rotation)
    siny_cosp = 2 * (w * z + x * y)
    cosy_cosp = 1 - 2 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)

    return roll, pitch, yaw