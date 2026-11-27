
import math


class ObjectTracker:

    def __init__(self, max_distance=60):
        self.objects = {}
        self.next_id = 1
        self.max_distance = max_distance

    def update(self, detections):
        updated = {}
        used_ids = set()

        for detection in detections:
            cx = detection["center_x"]
            cy = detection["center_y"]

            best_id = None
            best_distance = self.max_distance

            for object_id, old_position in self.objects.items():

                if object_id in used_ids:
                    continue

                ox, oy = old_position

                distance = math.sqrt(
                    (cx - ox) ** 2 + (cy - oy) ** 2
                )

                if distance < best_distance:
                    best_distance = distance
                    best_id = object_id

            if best_id is None:
                best_id = self.next_id
                self.next_id += 1

            updated[best_id] = (cx, cy)
            used_ids.add(best_id)

            detection["id"] = best_id

        self.objects = updated

        return detections
