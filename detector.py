from ultralytics import YOLO

model = YOLO("yolov8n.pt")

def detect_people(image_path):

    results = model(image_path)

    people_count = 0

    for result in results:
        for box in result.boxes:
            cls = int(box.cls)

            # YOLO class 0 = person
            if cls == 0:
                people_count += 1

    return people_count
