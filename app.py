from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    Response,
    request,
    session,
    jsonify
)

from openpyxl import load_workbook
from datetime import datetime

from attendance_system import (
    start_camera,
    stop_camera,
    generate_frames,
    activity_log
)

app = Flask(__name__)
app.secret_key = "attendance_system_2026"

# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():
    return render_template("index.html")


# ==========================================
# START CAMERA
# ==========================================

@app.route("/start")
def start():

    start_camera()

    return redirect(url_for("home"))


# ==========================================
# STOP CAMERA
# ==========================================

@app.route("/stop")
def stop():

    stop_camera()

    return redirect(url_for("home"))


# ==========================================
# VIDEO FEED
# ==========================================

@app.route("/video_feed")
def video_feed():

    return Response(
        generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


# ==========================================
# LIVE ACTIVITY
# ==========================================

@app.route("/activity")
def activity():

    return jsonify(activity_log)


# ==========================================
# ADMIN LOGIN
# ==========================================

@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "attendance@2026":

            session["admin"] = True

            return redirect(url_for("admin_panel"))

        return render_template(
            "admin_login.html",
            error="Invalid Username or Password"
        )

    return render_template("admin_login.html")



# ==========================================
# ADMIN SEARCH PAGE
# ==========================================
@app.route("/admin_panel")
def admin_panel():

    if not session.get("admin"):
        return redirect(url_for("admin"))

    wb = load_workbook("attendance.xlsx")

    employees = wb.sheetnames

    print("Employees =", employees)

    return render_template(
        "admin.html",
        employees=employees
    )


# ==========================================
# SEARCH ATTENDANCE
# ==========================================

@app.route("/search", methods=["POST"])
def search():

    if not session.get("admin"):

        return redirect(url_for("admin"))

    employee = request.form["employee"]

    selected_date = request.form["date"]

    # Convert YYYY-MM-DD to DD-MM-YYYY
    date = datetime.strptime(
        selected_date,
        "%Y-%m-%d"
    ).strftime("%d-%m-%Y")

    wb = load_workbook("attendance.xlsx")

    ws = wb[employee]

    sessions = []

    total_seconds = 0

    for row in ws.iter_rows(min_row=2, values_only=True):

        if row[0] != date:
            continue

        if row[2] == "Total Productive Hours":
            continue

        sessions.append({

            "time_in": row[1],
            "time_out": row[2],
            "duration": row[3]

        })

        if row[3]:

            try:

                h, m, s = map(int, row[3].split(":"))

                total_seconds += h * 3600 + m * 60 + s

            except:

                pass

    hours = total_seconds // 3600

    minutes = (total_seconds % 3600) // 60

    seconds = total_seconds % 60

    total = f"{hours:02}:{minutes:02}:{seconds:02}"

    return render_template(

        "result.html",

        employee=employee,

        date=date,

        sessions=sessions,

        total=total

    )



# ==========================================
# ADMIN LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect(url_for("home"))


# ==========================================
# RUN APP
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        threaded=True
    )