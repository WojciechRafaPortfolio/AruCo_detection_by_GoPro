import cv2
import os
import time


# Function to capture and save an image
def capture_and_save_image(folder_path, file_path):
    # Open the webcam
    cap = cv2.VideoCapture(file_path)

    if not cap.isOpened():
        raise Exception('Cannot open video file')
        exit()

    print("Press 's' to capture an image and save it, or 'q' to quit.")

    image_nr: int = 1

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to capture frame.")
            break

        # Display the live video frame
        resized_frame = cv2.resize(frame, (900, 500), interpolation=cv2.INTER_AREA)
        cv2.imshow("Press 's' to capture or 'q' to quit", resized_frame)

        # Check for key press
        key = cv2.waitKey(1) & 0xFF
        if key == ord('s'):  # Press 's' to save the image
            if folder_path:
                # Generate a unique filename based on the current time
                filename = f"capture_{int(time.time())}.png"
                full_path = os.path.join(folder_path, filename)

                # Save the image as a PNG file
                cv2.imwrite(full_path, frame)
                print(f"Image saved at {full_path}")
            else:
                print("No folder path provided.")

        elif key == ord('q'):  # Press 'q' to quit the program
            break

        if cap.get(cv2.CAP_PROP_POS_FRAMES) >= cap.get(cv2.CAP_PROP_FRAME_COUNT):
            print("End of video.")
            break

    # Release the capture and close OpenCV windows
    cap.release()
    cv2.destroyAllWindows()

main_folder = "../big_files/Calibration_images/"
camera_name = "GoPro_11Black"
file_name = "GX010020.MP4"
# Specify the folder path to save images (change this to your desired path)

# Ensure the folder exists
print("Run script path: ")
print(os.path.abspath(__file__))
if not os.path.exists(main_folder + camera_name):
    print(os.path)
    raise RuntimeError("Folder not found")


# Run the function to capture and save images
capture_and_save_image(main_folder + camera_name, main_folder + camera_name + "/" + file_name)
