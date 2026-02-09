from asyncio import sleep, run
import numpy as np
import cv2
import requests 

# import the necessary packages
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
    return f"http://192.168.1.{cameraNumber}/cgi-bin/aw_ptz?cmd=%23PTS{speedHorizontal}50&res=1"

# initialize the HOG descriptor/person detector
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

cv2.startWindowThread()

lastTimeRequestSent = 0

def getCameraIndex():
    ## Get the camera index
    cameraIndex = 0
    cameraIndex = int(input("Enter the screenRec index (0 for default): "))
    return cameraIndex

def getCameraNumber():
    ## Get the camera number
    cameraNumber = 1
    cameraNumber = int(input("Enter the camera number (1 for default): "))
    if ([1, 2, 3, 4].count(cameraNumber) == 0):
        print("Invalid camera number")
        return getCameraNumber()
    return cameraNumber

def getCap():
    try:
        cameraIndex = getCameraIndex()
        cap = cv2.VideoCapture(cameraIndex)
        return cap
    except:
        print("Camera not found")
        return getCap()

async def sendRequest(url):
    global lastTimeRequestSent
    currentTime = cv2.getTickCount()
    if (currentTime - lastTimeRequestSent) / cv2.getTickFrequency() < 0.1:
        print("Request sent too soon")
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

async def main():
    # open webcam video stream
    # Have user choose camera
    cap = getCap()

    # Get camera number
    camera = getCameraNumber()

    # the output will be written to output.avi
    out = cv2.VideoWriter(
        'output.avi',
        cv2.VideoWriter_fourcc(*'MJPG'),
        15.,
        (640, 480)
    )

    # initialize camera position
    camera_position_horizontal = 320
    camera_position_vertical = 240

    # flag to indicate whether to send HTTP requests or not
    global send_requests
    send_requests = True

    while True:

        # Capture frame-by-frame
        ret, frame = cap.read()

        # resizing for faster detection
        if frame is not None:
            frame = cv2.resize(frame, (640, 480))
            # using a greyscale picture, also for faster detection
            gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

            # detect people in the image
            # returns the bounding boxes for the detected objects
            boxes, weights = hog.detectMultiScale(frame, winStride=(8, 8))

            boxes = np.array([[x, y, x + w, y + h] for (x, y, w, h) in boxes])

            for (xA, yA, xB, yB) in boxes:
                # display the detected boxes in the colour picture
                cv2.rectangle(frame, (xA, yA), (xB, yB),
                              (0, 255, 0), 2)

                # calculate the center of the detected person
                person_center_horizontal = (xA + xB) // 2
                person_center_vertical = (yA + yB) // 2

                # calculate the speed based on the distance from the center
                distance_from_center_horizontal = person_center_horizontal - camera_position_horizontal
                speedHorizontal = 50 + (distance_from_center_horizontal/10)  # adjust the speed based on your preference
                # If speed is low, set to 0
                if speedHorizontal < 10 and speedHorizontal > -10:
                    speedHorizontal = 0

                # if speed if large, lower
                if speedHorizontal > 70:
                    speedHorizontal = 70

                # if speed if large, lower
                if speedHorizontal < -70:
                    speedHorizontal = -70

                # calculate the speed based on the distance from the center
                distance_from_center_vertical = abs(person_center_vertical - camera_position_vertical)
                speedVertical = 50 + (distance_from_center_vertical/10)  # adjust the speed based on your preference


                
                # send a request to move the camera based on the person's position
                # If there is a person detected
                if send_requests:
                    await sendRequest((urlCameraSpeed(camera, round(speedHorizontal), round(speedVertical))))
                

            # Write the output video 
            out.write(frame.astype('uint8'))

            # Display the resulting frame
            cv2.imshow('frame', frame)

            # listen for keyboard inputs
            key = cv2.waitKey(1)
            if key == ord('q'):
                break
            elif key == ord('a'):
                ## Send a request to the left
                await sendRequest(urlLeft)
            elif key == ord('d'):
                ## Send a request to the right
                await sendRequest(urlRight)
            elif key == ord('p'):
                # toggle the send_requests flag
                send_requests = not send_requests

            # adjust camera position based on keyboard inputs
            camera_position_horizontal = max(0, min(camera_position_horizontal, 640))
            camera_position_vertical = max(0, min(camera_position_vertical, 480))

            # draw a line to represent the camera position
            cv2.line(frame, (camera_position_horizontal, 0), (camera_position_horizontal, 480), (255, 0, 0), 2)

    # When everything done, release the capture
    cap.release()
    # and release the output
    out.release()

    # finally, close the window
    cv2.destroyAllWindows()
    cv2.waitKey(1)

if __name__ == "__main__":
    run(main())
