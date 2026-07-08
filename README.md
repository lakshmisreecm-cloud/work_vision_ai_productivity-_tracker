# work_vision_ai_productivity-_tracker
AI-powered Face Recognition Attendance Management System developed using TensorFlow Lite, OpenCV, Flask, and Python. The system performs real-time face recognition, records attendance automatically, maintains employee login/logout records, calculates productive working hours, provides an admin dashboard, and supports secure attendance management through a web interface.

## Project Overview

This project is an AI-powered Attendance Management System that automates employee attendance using real-time face recognition. The system identifies registered employees through a webcam, records their login and logout times, calculates total productive working hours, and stores attendance records automatically. A Flask-based web application provides a user-friendly interface for monitoring attendance, while an admin panel enables secure access to attendance reports.

The system was developed as part of an M.Tech project to demonstrate the integration of Artificial Intelligence, Computer Vision, and Web Technologies for smart attendance management.


## Key Features

* Real-time face recognition using TensorFlow Lite
* Automatic employee login and logout detection
* Time In and Time Out recording
* Automatic calculation of session duration
* Total productive hours calculation
* Live webcam feed on the website
* Live activity log showing employee check-in and check-out events
* Voice announcements for:

  * Welcome (Access Granted)
  * Goodbye
  * Access Denied for unknown persons
* Secure Admin Login using username and password
* Search attendance records by employee name and date
* Professional attendance report dashboard
* Attendance data stored automatically in Excel


## Technologies Used

* Python
* Flask
* OpenCV
* TensorFlow Lite
* NumPy
* OpenPyXL
* HTML
* CSS
* JavaScript
* Haar Cascade Face Detection



## Project Workflow

1. Camera captures live video.
2. Faces are detected using OpenCV.
3. TensorFlow Lite recognizes registered employees.
4. Attendance is recorded automatically.
5. Login and logout times are saved.
6. Productive working hours are calculated.
7. Activity is displayed on the website.
8. Admin can securely view attendance records.



## Project Structure


AI-Attendance-System
│
├── app.py
├── attendance_system.py
├── model.tflite
├── labels.txt
├── requirements.txt
│
├── templates
│   ├── index.html
│   ├── admin_login.html
│   ├── admin.html
│   └── result.html
│
├── static
│   └── style.css
│
├── audio
│   ├── welcome_sree.mp3
│   ├── goodbye_sree.mp3
│   └── access_denied.mp3
│
└── README.md


## Future Improvements

* Database integration (MySQL/SQLite)
* Email attendance reports
* Face registration through the website
* Attendance analytics with graphs
* QR code and RFID integration
* Multi-camera support
* Cloud deployment



## Author

**Sreelakshmi C M**

M.Tech – Signal Processing and Embedded Systems




