import cv2
import numpy as np
import tensorflow as tf
import pygame

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

from datetime import datetime, timedelta
from pathlib import Path

# ==========================================
# SETTINGS
# ==========================================

MODEL_PATH = "model.tflite"
LABEL_PATH = "labels.txt"
EXCEL_FILE = "attendance.xlsx"

CONFIDENCE_THRESHOLD = 0.65
REQUIRED_FRAMES = 8
SCAN_DELAY = 5

# ==========================================
# AUDIO
# ==========================================

pygame.mixer.init()

# ==========================================
# CAMERA STATE
# ==========================================

cap = None
running = False

# Prevent repeated "Access Denied" voice
last_unknown_voice = datetime.min


# ==========================================
# PLAY AUDIO
# ==========================================

def play_audio(file):

    if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()

    pygame.mixer.music.load(file)

    pygame.mixer.music.play()

# ==========================================
# LIVE ACTIVITY LOG
# ==========================================

activity_log = []

# ==========================================
# PERSON STATE
# ==========================================

people = {

    "Sree": {

        "inside": False,
        "time_in": None,
        "frames": 0,
        "last_scan": datetime.min

    },

    "Danashyam": {

        "inside": False,
        "time_in": None,
        "frames": 0,
        "last_scan": datetime.min

    }

}

# ==========================================
# CREATE EXCEL
# ==========================================

def create_workbook():

    if Path(EXCEL_FILE).exists():
        return

    wb = Workbook()

    wb.remove(wb.active)

    for person in people:

        ws = wb.create_sheet(person)

        ws.append([
            "Date",
            "Time In",
            "Time Out",
            "Session Hours"
        ])

        for cell in ws[1]:
            cell.font = Font(bold=True)

    wb.save(EXCEL_FILE)


create_workbook()


# ==========================================
# OPEN EXCEL
# ==========================================

def get_sheet(person):

    wb = load_workbook(EXCEL_FILE)

    return wb, wb[person]


# ==========================================
# DATE / TIME
# ==========================================

def current_date():

    return datetime.now().strftime("%d-%m-%Y")


def current_time():

    return datetime.now().strftime("%I:%M:%S %p")


# ==========================================
# TOTAL PRODUCTIVE HOURS
# ==========================================

def calculate_total_hours(person):

    wb, ws = get_sheet(person)

    total_seconds = 0

    for row in range(2, ws.max_row + 1):

        session = ws.cell(row, 4).value

        if session is None:
            continue

        if session == "":
            continue

        if session == "Total Productive Hours":
            continue

        try:

            h, m, s = map(int, session.split(":"))

            total_seconds += h * 3600 + m * 60 + s

        except:

            pass

    hours = total_seconds // 3600

    minutes = (total_seconds % 3600) // 60

    seconds = total_seconds % 60

    ws.append([
        "",
        "",
        "Total Productive Hours",
        f"{hours:02}:{minutes:02}:{seconds:02}"
    ])

    wb.save(EXCEL_FILE)

# ==========================================
# TIME IN
# ==========================================

def time_in(person):

    wb, ws = get_sheet(person)

    ws.append([
        current_date(),
        current_time(),
        "",
        ""
    ])

    wb.save(EXCEL_FILE)

    people[person]["inside"] = True

    people[person]["time_in"] = datetime.now()

    # --------------------------
    # Update Website Activity
    # --------------------------

    activity_log.insert(
        0,
        {
            "name": person,
            "status": "IN",
            "time": current_time()
        }
    )

    # Keep only latest 10 activities
    if len(activity_log) > 10:
        activity_log.pop()

    # --------------------------
    # Play Welcome Audio
    # --------------------------

    if person == "Sree":

        play_audio("audio/welcome_sree.mp3")





# ==========================================
# TIME OUT
# ==========================================

def time_out(person):

    if people[person]["time_in"] is None:
        return

    wb, ws = get_sheet(person)

    last = ws.max_row

    now = datetime.now()

    ws.cell(last, 3).value = current_time()

    diff = now - people[person]["time_in"]

    seconds = int(diff.total_seconds())

    h = seconds // 3600

    m = (seconds % 3600) // 60

    s = seconds % 60

    ws.cell(last, 4).value = f"{h:02}:{m:02}:{s:02}"

    wb.save(EXCEL_FILE)

    people[person]["inside"] = False

    people[person]["time_in"] = None

    # ==========================
    # ACTIVITY LOG
    # ==========================

    activity_log.insert(
        0,
        {
            "name": person,
            "status": "OUT",
            "time": current_time()
        }
    )

    if len(activity_log) > 10:
        activity_log.pop()

    # ==========================
    # VOICE
    # ==========================

    if person == "Sree":

        play_audio("audio/goodbye_sree.mp3")


# ==========================================
# LOAD MODEL
# ==========================================

interpreter = tf.lite.Interpreter(model_path=MODEL_PATH)

interpreter.allocate_tensors()

input_details = interpreter.get_input_details()

output_details = interpreter.get_output_details()

with open(LABEL_PATH) as f:

    labels = [

        line.strip().split(" ", 1)[-1].lower()

        for line in f

    ]


# ==========================================
# FACE DETECTOR
# ==========================================

face_cascade = cv2.CascadeClassifier(

    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"

)


# ==========================================
# RECOGNITION
# ==========================================

def recognize(face):

    face = cv2.resize(face, (224, 224))

    face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)

    face = (face.astype(np.float32) / 127.5) - 1

    face = np.expand_dims(face, axis=0)

    interpreter.set_tensor(

        input_details[0]["index"],

        face

    )

    interpreter.invoke()

    output = interpreter.get_tensor(

        output_details[0]["index"]

    )

    index = np.argmax(output)

    confidence = float(output[0][index])

    label = labels[index]

    if confidence < CONFIDENCE_THRESHOLD:

        return "Unknown"

    if "sree" in label:

        return "Sree"

    if "danashyam" in label:

        return "Danashyam"

    return "Unknown"
# ==========================================
# START CAMERA
# ==========================================

def start_camera():

    global running

    running = True

    print("Attendance Started")

# ==========================================
# STOP CAMERA
# ==========================================

def stop_camera():

    global running

    running = False
    print("Attendance Stopped")


# ==========================================
# VIDEO STREAM
# ==========================================

def generate_frames():

    global cap
    global running

    cap = cv2.VideoCapture(0)

    while running:

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(70, 70)
        )

        for (x, y, w, h) in faces:

            roi = frame[y:y+h, x:x+w]

            person = recognize(roi)

            # Default color for Unknown
            color = (0, 0, 255)

            # ==========================================
            # UNKNOWN PERSON
            # ==========================================

            global last_unknown_voice

            if person == "Unknown":

                now = datetime.now()

                if (now - last_unknown_voice) >= timedelta(seconds=5):

                    play_audio("audio/access_denied.mp3")

                    last_unknown_voice = now

            # ==========================================
            # KNOWN PERSON
            # ==========================================

            else:

                p = people[person]

                p["frames"] += 1

                if p["frames"] >= REQUIRED_FRAMES:

                    p["frames"] = 0

                    now = datetime.now()

                    if (now - p["last_scan"]) >= timedelta(seconds=SCAN_DELAY):

                        p["last_scan"] = now

                        if p["inside"]:

                            time_out(person)

                        else:

                            time_in(person)

                color = (0, 255, 0)

            # ==========================================
            # DRAW FACE
            # ==========================================

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                color,
                2
            )

            cv2.putText(
                frame,
                person,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

        ret, buffer = cv2.imencode(".jpg", frame)

        frame = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame +
            b'\r\n'
        )

        

    # ==========================
    # CAMERA CLOSED
    # ==========================

    for person in people:

        if people[person]["inside"]:

            time_out(person)

    for person in people:

        calculate_total_hours(person)

    if cap is not None:

        cap.release()

    cv2.destroyAllWindows()

    print("Camera Closed")