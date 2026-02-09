import cv2
from ultralytics import YOLO
import numpy as np
from asyncio import sleep, run
import requests 

items = [
    "person", "bicycle", "car", "motorbike", "airplane", "bus", "train", "truck", "boat", 
    "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat", 
    "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack", 
    "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball", 
    "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket", 
    "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple", 
    "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", 
    "chair", "sofa", "pottedplant", "bed", "diningtable", "toilet", "tvmonitor", 
    "laptop", "mouse", "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", 
    "sink", "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier", 
    "toothbrush"
]

urlLeft = "http://192.168.1.172/cgi-bin/aw_ptz?cmd=%23PTS3050&res=1"
urlRight = "http://192.168.1.172/cgi-bin/aw_ptz?cmd=%23PTS7050&res=1"
urlStop = "http://192.168.1.172/cgi-bin/aw_ptz?cmd=%23PTS5050&res=1"

doVertical = False

def urlCameraSpeed(camera, speedHorizontal, speedVertical):
    cameraNumber = 172
    if camera == 1:
        cameraNumber = 172
    elif camera == 2:
        cameraNumber = 166
    elif camera == 3:
        cameraNumber = 167
    elif camera == 4:
        cameraNumber = 168
    return f"http://192.168.1.{cameraNumber}/cgi-bin/aw_ptz?cmd=%23PTS{speedHorizontal}{speedVertical}&res=1"

lastTimeRequestSent = 0
cameraSpeed = 0

def getCameraSpeed(move_camera_to):
    global cameraSpeed
    ## Faster deceleration than acceleration
    if move_camera_to == 0:
        cameraSpeed = cameraSpeed * 0.8 + move_camera_to * 0.2
    else:
        cameraSpeed = cameraSpeed * 0.97 + move_camera_to * 0.03
    if abs(cameraSpeed) < 1:
        cameraSpeed = 0
    return cameraSpeed

def getCameraIndex():
    cameraIndex = 0
    cameraIndex = int(input("Enter the screenRec index (0 for default): "))
    return cameraIndex

def getCameraNumber():
    cameraNumber = 1
    cameraNumber = int(input("Enter the camera number (1 for default): "))
    if ([1, 2, 3, 4].count(cameraNumber) == 0):
        print("Invalid camera number")
        return getCameraNumber()
    return cameraNumber

async def sendRequest(url):
    global lastTimeRequestSent
    currentTime = cv2.getTickCount()
    if (currentTime - lastTimeRequestSent) / cv2.getTickFrequency() < 0.1:
        return

    lastTimeRequestSent = currentTime
    if not send_requests:
        print("Not sending request")
        return
    if url == urlLeft:
        print("Sending request to move camera to the left")
    elif url == urlRight:
        print("Sending request to move camera to the right")
    elif url == urlStop:
        print("Sending request to stop the camera")
    try:
        requests.get(url)
    except:
        print("No connection")
    print("Request sent")

def getCap():
    try:
        cameraIndex = getCameraIndex()
        cap = cv2.VideoCapture(cameraIndex)
        return cap
    except:
        print("Camera not found")
        return getCap()

async def main():
    cap = getCap()
    camera = 1
    model = YOLO("yolov8m.pt")

    ret, frame = cap.read()
    if not ret:
        print("Failed to read from camera")
        return

    frame_height, frame_width, _ = frame.shape

    global send_requests
    send_requests = True

    move_camera_to = 0
    
    # New variable to store the ID of the first person detected
    first_person_id = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame, device="mps")
        result = results[0]
        bboxes = np.array(result.boxes.xyxy.cpu(), dtype="int")
        classes = np.array(result.boxes.cls.cpu(), dtype="int")
        
        # Get track IDs
        track_ids = result.boxes.id.cpu().numpy().astype(int) if result.boxes.id is not None else None

        for idx, (cls, bbox) in enumerate(zip(classes, bboxes)):
            if items[cls] == "person":
                if first_person_id is None and track_ids is not None:
                    first_person_id = track_ids[idx]
                
                if track_ids is None or track_ids[idx] == first_person_id:
                    (x, y, x2, y2) = bbox
                    cv2.rectangle(frame, (x, y), (x2, y2), (0, 0, 225), 2)
                    cv2.putText(frame, f"Person {first_person_id}", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

                    person_center_horizontal = (x + x2) // 2

                    if abs(person_center_horizontal - frame_width // 2) < 150:
                        move_camera_to = 0
                    elif person_center_horizontal < frame_width // 2:
                        move_camera_to = -50
                    elif person_center_horizontal > frame_width // 2:
                        move_camera_to = 50
                    else:
                        move_camera_to = 0

                    if send_requests:
                        camera_speed = getCameraSpeed(move_camera_to)
                        # Move camera_speed to have 50 as still
                        camera_speed += 50
                        sendRequest(urlCameraSpeed(camera, camera_speed, 50))
                    
                    break  # Exit the loop after processing the first (and only) tracked person

        cv2.imshow("Img", frame)
        key = cv2.waitKey(1)
        if key == 27 or key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run(main())