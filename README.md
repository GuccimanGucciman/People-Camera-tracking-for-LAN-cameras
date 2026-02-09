# RGS Camera Controls V2

Track a person in a video feed and drive Panasonic-style PTZ cameras over HTTP. This repo includes two tracking approaches:

- YOLOv8 tracker in [main.py](main.py) (recommended)
- OpenCV HOG people detector in [peoplefinder.py](peoplefinder.py) (legacy)

Both scripts read from a local capture device and send PTZ speed commands to cameras on the LAN.

## Features

- Real-time person detection and tracking
- Automatic pan control to keep a person near frame center
- Optional manual controls (legacy script)
- Simple HTTP command interface for multiple cameras

## Requirements

- Python 3.9+
- macOS with Apple Silicon recommended for `mps` acceleration
- A PTZ camera reachable on the local network

Python packages:

- `opencv-python`
- `numpy`
- `requests`
- `ultralytics` (YOLOv8, for `main.py` only)

## Setup

1. Create a virtual environment (optional but recommended).
2. Install dependencies:

```bash
pip install opencv-python numpy requests ultralytics
```

3. Update the camera IP mapping if needed in `urlCameraSpeed()` inside each script.

## Usage

### YOLOv8 tracker (recommended)

```bash
python main.py
```

- Prompts for the capture index (0 is default webcam).
- Detects people and tracks the first detected person.
- Sends PTZ speed commands to keep the person centered horizontally.

### OpenCV HOG tracker (legacy)

```bash
python peoplefinder.py
```

- Prompts for capture index and camera number.
- Uses HOG people detection (lower accuracy, no tracking IDs).
- Writes a local `output.avi` recording.

#### Controls (legacy)

- `q` quit
- `a` pan left (manual)
- `d` pan right (manual)
- `p` toggle request sending

## Configuration Notes

- PTZ requests are sent to hard-coded LAN IPs (`192.168.1.x`).
- Change `urlLeft`, `urlRight`, `urlStop`, and the mapping in `urlCameraSpeed()` for your setup.
- The YOLO script uses `device="mps"` for Apple Silicon; change to `cpu` or `cuda` as needed.

## Troubleshooting

- If the window opens but no video appears, verify the capture index.
- If PTZ does not move, confirm the camera IP and that HTTP control is enabled.
- If detections are slow, try a smaller YOLO model (for example `yolov8n.pt`).

## Project Files

- [main.py](main.py) YOLOv8 tracking and PTZ control
- [peoplefinder.py](peoplefinder.py) HOG tracking and PTZ control
- [classes.txt](classes.txt) COCO class labels

## License

No license file is included. Add one if you plan to share or distribute this project.
