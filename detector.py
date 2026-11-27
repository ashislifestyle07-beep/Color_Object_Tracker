
import cv2
import numpy as np

COLOR_RANGES = {
    "red": [
        (np.array([0, 100, 100]), np.array([10, 255, 255])),
        (np.array([160, 100, 100]), np.array([180, 255, 255]))
    ],
    "green": [
        (np.array([35, 70, 70]), np.array([85, 255, 255]))
    ],
    "blue": [
        (np.array([90, 70, 70]), np.array([130, 255, 255]))
    ]
}


def detect_objects(frame, selected_color):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    ranges = COLOR_RANGES.get(selected_color.lower())

    if not ranges:
        return frame, 0, []

    mask = np.zeros(hsv.shape[:2], dtype=np.uint8)

    for lower, upper in ranges:
        part = cv2.inRange(hsv, lower, upper)
        mask = cv2.bitwise_or(mask, part)

    kernel = np.ones((5, 5), np.uint8)

    mask = cv2.morphologyEx(
        mask, cv2.MORPH_OPEN, kernel
    )

    mask = cv2.morphologyEx(
        mask, cv2.MORPH_CLOSE, kernel
    )

    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    objects = []

    for contour in contours:
        area = cv2.contourArea(contour)

        if area > 500:
            x, y, w, h = cv2.boundingRect(contour)

            objects.append({
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "area": int(area),
                "center_x": x + w // 2,
                "center_y": y + h // 2
            })

    return mask, len(objects), objects
