import cv2
import numpy as np
import json
import os


# =========================
# Load calibration matrix
# =========================
def load_calibration():
    with open("calibration/calibration.json", "r") as f:
        data = json.load(f)

    return np.array(data["H"])


# =========================
# Convert pixel -> robot
# =========================
def pixel_to_robot(u, v, H):
    p = np.array([u, v, 1.0]).reshape(3, 1)

    pr = H @ p
    pr = pr / pr[2]

    return pr[0][0], pr[1][0]


# =========================
# Detect colored objects
# =========================
def detect_objects(show_windows=True):
    H = load_calibration()
    results = []

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("❌ Camera not detected")
        return []

    ret, frame = cap.read()
    cap.release()

    if not ret:
        print("❌ Failed to capture image")
        return []

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    lower = np.array([0, 50, 50])
    upper = np.array([179, 255, 255])

    mask = cv2.inRange(hsv, lower, upper)

    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for cnt in contours:
        area = cv2.contourArea(cnt)

        if area < 500:
            continue

        M = cv2.moments(cnt)
        if M["m00"] == 0:
            continue

        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])

        X, Y = pixel_to_robot(cx, cy, H)

        results.append({
            "pixel": (cx, cy),
            "robot": (float(X), float(Y))
        })

        # Draw center
        cv2.circle(frame, (cx, cy), 6, (0, 0, 255), -1)

    # =========================
    # Save annotated image
    # =========================
    os.makedirs("output", exist_ok=True)

    output_path = os.path.join("output", "annotated_result.jpg")
    cv2.imwrite(output_path, frame)

    print(f"\n🖼 Annotated image saved to {output_path}")

    # Show windows if requested
    if show_windows:
        cv2.imshow("Frame", frame)
        cv2.imshow("Mask", mask)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    return results


# Standalone test mode
if __name__ == "__main__":
    objs = detect_objects(show_windows=True)

    print(f"\nFound {len(objs)} objects\n")

    for i, obj in enumerate(objs):
        print(f"Object {i+1}")
        print(f"  Pixel (u,v): {obj['pixel']}")
        print(f"  Robot (X,Y): ({obj['robot'][0]:.2f}, {obj['robot'][1]:.2f})\n")
