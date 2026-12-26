
import sqlite3
from flask import Blueprint, render_template_string, request, redirect, url_for

DB_NAME = "caretimeline.db"

patient_bp = Blueprint("patient_profile", __name__)

def init_patient_table():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS patient_profile (
            id INTEGER PRIMARY KEY,
            patient_name TEXT,
            patient_id TEXT,
            age INTEGER,
            gender TEXT,
            recovery_date TEXT,
            treatment TEXT,
            doctor_name TEXT,
            emergency_contact TEXT
        )
    """)
    conn.commit()
    conn.close()


PROFILE_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>CareTimeLine - Patient Profile</title>
<style>
body {
    font-family: Arial;
    background: #f0f5fa;
    padding: 30px;
}
.card {
    max-width: 650px;
    margin: auto;
    background: white;
    padding: 30px;
    border-radius: 15px;
    box-shadow: 0 5px 20px #ccd6e0;
}
h1 { color: #17345c; }
label {
    display: block;
    margin-top: 15px;
    font-weight: bold;
}
input, select, textarea {
    width: 100%;
    padding: 10px;
    margin-top: 5px;
    box-sizing: border-box;
    border: 1px solid #ccd6e0;
    border-radius: 8px;
}
button {
    margin-top: 20px;
    padding: 12px;
    background: #087f8c;
    color: white;
    border: none;
    border-radius: 8px;
    cursor: pointer;
}
</style>
</head>
<body>
<div class="card">
<h1>Patient Profile</h1>
<p>Enter patient information below.</p>
<form method="POST">
<label>Patient Name</label>
<input name="patient_name" required value="{{p.patient_name or ''}}">

<label>Patient ID</label>
<input name="patient_id" value="{{p.patient_id or ''}}">

<label>Age</label>
<input name="age" type="number" min="0" max="120" value="{{p.age or ''}}">

<label>Gender</label>
<select name="gender">
<option value="">Select</option>
<option>Female</option>
<option>Male</option>
<option>Other</option>
</select>

<label>Recovery Start Date</label>
<input name="recovery_date" type="date" value="{{p.recovery_date or ''}}">

<label>Surgery / Treatment Details</label>
<textarea name="treatment">{{p.treatment or ''}}</textarea>

<label>Doctor Name</label>
<input name="doctor_name" value="{{p.doctor_name or ''}}">

<label>Emergency Contact</label>
<input name="emergency_contact" value="{{p.emergency_contact or ''}}">

<button type="submit">Save Patient Profile</button>
</form>
<p><a href="/">Back to Dashboard</a></p>
</div>
</body>
</html>
"""


@patient_bp.route("/patient-profile", methods=["GET", "POST"])
def profile():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    if request.method == "POST":
        data = request.form

        conn.execute("""
            INSERT OR REPLACE INTO patient_profile (
                id, patient_name, patient_id, age, gender,
                recovery_date, treatment, doctor_name, emergency_contact
            )
            VALUES (
                1, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            data.get("patient_name", ""),
            data.get("patient_id", ""),
            data.get("age") or None,
            data.get("gender", ""),
            data.get("recovery_date", ""),
            data.get("treatment", ""),
            data.get("doctor_name", ""),
            data.get("emergency_contact", "")
        ))

        conn.commit()
        conn.close()
        return redirect(url_for("patient_profile.profile"))

    p = conn.execute(
        "SELECT * FROM patient_profile WHERE id=1"
    ).fetchone()

    if p is None:
        p = {}

    conn.close()
    return render_template_string(PROFILE_HTML, p=p)
