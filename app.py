
from flask import Flask, render_template, Response, jsonify, request
import cv2
import threading
import time
from datetime import datetime

from detector import detect_objects
from tracker import ObjectTracker

app = Flask(__name__)

camera = None
camera_lock = threading.Lock()

selected_color = "red"
tracking_enabled = True

tracker = ObjectTracker()

stats = {
    "total_frames": 0,
    "total_detections": 0,
    "current_objects": 0,
    "color": "red",
    "history": []
}


def get_camera():
    global camera

    with camera_lock:
        if camera is None or not camera.isOpened():
            if camera is not None:
                camera.release()

            camera = cv2.VideoCapture(0)

        return camera


def generate_frames():
    global selected_color, tracking_enabled

    while True:
        cam = get_camera()

        if cam is None or not cam.isOpened():
            time.sleep(0.2)
            continue

        success, frame = cam.read()

        if not success:
            time.sleep(0.1)
            continue

        color = selected_color

        mask, count, objects = detect_objects(
            frame, color
        )

        if tracking_enabled:
            objects = tracker.update(objects)

        for obj in objects:
            x = obj["x"]
            y = obj["y"]
            w = obj["width"]
            h = obj["height"]

            object_id = obj.get("id", 0)

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Object {object_id}",
                (x, max(20, y - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        cv2.putText(
            frame,
            f"Color: {color.upper()}",
            (20, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2
        )

        cv2.putText(
            frame,
            f"Objects: {count}",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        stats["total_frames"] += 1
        stats["current_objects"] = count
        stats["color"] = color

        if count > 0:
            stats["total_detections"] += count

        for obj in objects:
            stats["history"].append({
                "id": obj.get("id", 0),
                "color": color,
                "x": obj["center_x"],
                "y": obj["center_y"],
                "time": datetime.now().strftime("%H:%M:%S")
            })

        stats["history"] = stats["history"][-100:]

        if not tracking_enabled:
            tracker.objects.clear()

        success, buffer = cv2.imencode(
            ".jpg", frame,
            [cv2.IMWRITE_JPEG_QUALITY, 80]
        )

        if success:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + buffer.tobytes()
                + b"\r\n"
            )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/detection")
def detection():
    return render_template("detection.html")


@app.route("/tracking")
def tracking():
    return render_template("tracking.html")


@app.route("/analytics")
def analytics():
    return render_template("analytics.html")


@app.route("/video_feed")
def video_feed():
    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@app.route("/set_color", methods=["POST"])
def set_color():
    global selected_color

    data = request.get_json()
    color = data.get("color", "red").lower()

    if color not in ["red", "green", "blue"]:
        return jsonify({"error": "Invalid color"}), 400

    selected_color = color

    return jsonify({"success": True, "color": color})


@app.route("/toggle_tracking", methods=["POST"])
def toggle_tracking():
    global tracking_enabled

    data = request.get_json()
    tracking_enabled = bool(data.get("enabled", True))

    return jsonify({
        "success": True,
        "enabled": tracking_enabled
    })


@app.route("/stats")
def get_stats():
    return jsonify(stats)


@app.route("/reset", methods=["POST"])
def reset_stats():
    stats.update({
        "total_frames": 0,
        "total_detections": 0,
        "current_objects": 0,
        "color": selected_color,
        "history": []
    })

    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        threaded=True
    )
