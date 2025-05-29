import cv2
import numpy as np
import math

class CameraInternalParameters:
    def __init__(self, camera_name):
        print("File path: ", "camera_matrices/{}_matrix.csv".format(camera_name))
        self.camera_matrix = np.loadtxt("camera_matrices/{}_matrix.csv".format(camera_name), delimiter=',')
        self.dist_coeffs = np.loadtxt("camera_distortion/{}_distortion.csv".format(camera_name), delimiter=',')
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
        return (self.convertion_ratio_longitude * (longitude - self.init_longitude),
                self.convertion_ratio_latitude * (latitude - self.init_latitude))

    def cartesian_mm_to_coordinates(self, pos_x, pos_y):
        return (pos_x / self.convertion_ratio_longitude + self.init_longitude,
                pos_y / self.convertion_ratio_latitude + self.init_latitude)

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