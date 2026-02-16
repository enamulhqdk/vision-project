import cv2
import numpy as np
import json

# Global storage
image_points = []
robot_points = []
last_frame = None


def mouse_callback(event, x, y, flags, param):
    global image_points

    if event == cv2.EVENT_LBUTTONDOWN:
        print(f"Clicked pixel: ({x}, {y})")
        image_points.append((x, y))


def run_calibration_capture():
    global image_points, robot_points, last_frame

    cap = cv2.VideoCapture(0)  # If camera fails, try 1

    if not cap.isOpened():
        print("❌ Camera not detected.")
        return

    cv2.namedWindow("Calibration")
    cv2.setMouseCallback("Calibration", mouse_callback)

    print("📸 Click at least 4 points on the image.")
    print("Press 'q' to finish.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame.")
            break

        last_frame = frame.copy()

        # Draw clicked points
        for point in image_points:
            cv2.circle(frame, point, 5, (0, 0, 255), -1)

        cv2.imshow("Calibration", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

    if len(image_points) < 4:
        print("❌ Need at least 4 points.")
        return

    print("\nNow enter corresponding robot coordinates:")

    for p in image_points:
        x_robot = float(input(f"Enter robot X for pixel {p}: "))
        y_robot = float(input(f"Enter robot Y for pixel {p}: "))
        robot_points.append((x_robot, y_robot))

    img_pts = np.array(image_points, dtype=np.float32)
    rob_pts = np.array(robot_points, dtype=np.float32)

    H, mask = cv2.findHomography(img_pts, rob_pts)

    print("\n✅ Homography matrix:")
    print(H)

    save_calibration(H, last_frame.shape[1], last_frame.shape[0])


def save_calibration(H, width, height):
    data = {
        "H": H.tolist(),
        "image_width": width,
        "image_height": height
    }

    with open("calibration/calibration.json", "w") as f:
        json.dump(data, f, indent=4)

    print("\n✅ Calibration saved to calibration/calibration.json")


if __name__ == "__main__":
    run_calibration_capture()
