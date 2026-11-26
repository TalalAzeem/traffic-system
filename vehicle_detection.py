
import cv2
import logging

model = None
logger = logging.getLogger(__name__)

def detect_vehicles(frame):
    global model
    if model is None:
        try:
            from ultralytics import YOLO
            model = YOLO("yolov8n.pt")
        except (ImportError, OSError, RuntimeError) as error:
            logger.warning("Vehicle detection is unavailable: %s", error)
            model = False

    if model is False:
        return frame, 0

    results = model(frame)
    count = 0
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            if cls in [2,3,5,7]:
                count += 1
                x1,y1,x2,y2 = map(int, box.xyxy[0])
                cv2.rectangle(frame,(x1,y1),(x2,y2),(0,255,0),2)
    return frame, count
