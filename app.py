from flask import Flask, request, redirect, url_for, render_template_string
import sqlite3
import os
from datetime import datetime, date, timedelta
from statistics import mean

app = Flask(__name__)
from patient_profile import patient_bp, init_patient_table

app.register_blueprint(patient_bp)

init_patient_table()
# --------------------------------------------------
# DATABASE SETTINGS
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "caretimeline.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            pain INTEGER,
            sleep TEXT,
            fatigue TEXT,
            mood TEXT,
            notes TEXT
        )
    """)

    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(reports)").fetchall()
    ]

    if "notes" not in columns:
        conn.execute("ALTER TABLE reports ADD COLUMN notes TEXT")

    conn.commit()
    conn.close()
init_db()
# --------------------------------------------------
# TRANSLATIONS
# --------------------------------------------------

TRANSLATIONS = {
    "en": {
        "title": "CareTimeline Patient Recovery Dashboard",
        "subtitle": "Monitor daily observations and recovery trends.",
        "total": "Total Reports",
        "latest_pain": "Latest Pain Level",
        "latest_mood": "Latest Mood",
        "checkin": "Daily Patient Check-In",
        "date": "Date",
        "pain": "Pain Level (0-10)",
        "sleep": "Sleep Quality",
        "fatigue": "Fatigue Level",
        "mood": "Mood",
        "notes": "Notes / Symptoms",
        "submit": "Save Check-in",
        "alerts": "Recovery Alerts",
        "weekly": "Weekly Summary",
        "comparison": "Latest vs Previous Comparison",
        "latest_entry": "Latest Check-in",
        "previous_entry": "Previous Check-in",
        "pain_change": "Pain Change",
        "no_previous": "Not enough records for comparison.",
        "week_count": "Check-ins in Last 7 Days",
        "avg_pain": "Average Pain",
        "high_fatigue": "High Fatigue Check-ins",
        "trend": "Weekly Pain Trend",
        "improving": "Pain is improving",
        "worsening": "Pain is increasing",
        "stable": "Pain is stable",
        "graph": "Pain Trend Graph",
        "history": "Recovery History",
        "profile": "Patient Profile",
        "doctor": "Doctor Report",
        "date_col": "Date",
        "pain_col": "Pain Level",
        "sleep_col": "Sleep",
        "fatigue_col": "Fatigue",
        "mood_col": "Mood",
        "notes_col": "Notes",
        "no_records": "No check-ins yet.",
        "alert_pain": "Pain has increased compared to the previous check-in.",
        "alert_fatigue": "Latest check-in reports high fatigue.",
        "good": "No major recovery alerts.",
        "poor": "Poor",
        "average": "Average",
        "good_sleep": "Good",
        "low": "Low",
        "medium": "Medium",
        "high": "High",
        "happy": "Happy",
        "neutral": "Neutral",
        "sad": "Sad",
        "print": "Print / Save as PDF",
        "back": "Back to Dashboard",
        "report_title": "CareTimeline - Doctor Report",
        "generated": "Report generated on",
        "disclaimer": "This report records user-entered information and is not a medical diagnosis."
    },

    "te": {
        "title": "కేర్ టైమ్‌లైన్ రికవరీ డాష్‌బోర్డ్",
        "subtitle": "రోజువారీ ఆరోగ్య వివరాలు మరియు రికవరీ ట్రెండ్ చూడండి.",
        "total": "మొత్తం రిపోర్టులు",
        "latest_pain": "తాజా నొప్పి స్థాయి",
        "latest_mood": "తాజా మూడ్",
        "checkin": "రోజువారీ ఆరోగ్య చెక్-ఇన్",
        "date": "తేదీ",
        "pain": "నొప్పి స్థాయి (0-10)",
        "sleep": "నిద్ర నాణ్యత",
        "fatigue": "అలసట స్థాయి",
        "mood": "మూడ్",
        "notes": "గమనికలు / లక్షణాలు",
        "submit": "చెక్-ఇన్ సేవ్ చేయి",
        "alerts": "రికవరీ హెచ్చరికలు",
        "weekly": "వారపు సారాంశం",
        "comparison": "తాజా చెక్-ఇన్ vs మునుపటి చెక్-ఇన్",
        "latest_entry": "తాజా చెక్-ఇన్",
        "previous_entry": "మునుపటి చెక్-ఇన్",
        "pain_change": "నొప్పిలో మార్పు",
        "no_previous": "పోల్చడానికి సరిపడా రికార్డులు లేవు.",
        "week_count": "గత 7 రోజుల చెక్-ఇన్లు",
        "avg_pain": "సగటు నొప్పి",
        "high_fatigue": "ఎక్కువ అలసట నమోదైన చెక్-ఇన్లు",
        "trend": "వారపు నొప్పి ట్రెండ్",
        "improving": "నొప్పి తగ్గుతోంది",
        "worsening": "నొప్పి పెరుగుతోంది",
        "stable": "నొప్పి స్థిరంగా ఉంది",
        "graph": "నొప్పి ట్రెండ్ గ్రాఫ్",
        "history": "రికవరీ చరిత్ర",
        "doctor": "డాక్టర్ రిపోర్ట్",
        "date_col": "తేదీ",
        "pain_col": "నొప్పి స్థాయి",
        "sleep_col": "నిద్ర",
        "fatigue_col": "అలసట",
        "mood_col": "మూడ్",
        "notes_col": "గమనికలు",
        "no_records": "ఇంకా చెక్-ఇన్లు లేవు.",
        "alert_pain": "మునుపటి చెక్-ఇన్‌తో పోలిస్తే నొప్పి పెరిగింది.",
        "alert_fatigue": "తాజా చెక్-ఇన్‌లో ఎక్కువ అలసట నమోదైంది.",
        "good": "ప్రధాన రికవరీ హెచ్చరికలు లేవు.",
        "poor": "తక్కువ",
        "average": "సగటు",
        "good_sleep": "మంచి",
        "low": "తక్కువ",
        "medium": "మధ్యస్థం",
        "high": "ఎక్కువ",
        "happy": "సంతోషంగా",
        "neutral": "సాధారణంగా",
        "sad": "బాధగా",
        "print": "ప్రింట్ / PDF గా సేవ్ చేయి",
        "back": "డాష్‌బోర్డ్‌కు తిరిగి వెళ్ళు",
        "report_title": "కేర్ టైమ్‌లైన్ - డాక్టర్ రిపోర్ట్",
        "generated": "రిపోర్ట్ తయారైన సమయం",
        "disclaimer": "ఈ రిపోర్ట్ వినియోగదారు నమోదు చేసిన వివరాలను చూపిస్తుంది. ఇది వైద్య నిర్ధారణ కాదు."
    },

    "hi": {
        "title": "CareTimeline रोगी रिकवरी डैशबोर्ड",
        "subtitle": "दैनिक स्वास्थ्य विवरण और रिकवरी ट्रेंड देखें।",
        "total": "कुल रिपोर्ट",
        "latest_pain": "नवीनतम दर्द स्तर",
        "latest_mood": "नवीनतम मनोदशा",
        "checkin": "दैनिक स्वास्थ्य चेक-इन",
        "date": "तारीख",
        "pain": "दर्द स्तर (0-10)",
        "sleep": "नींद की गुणवत्ता",
        "fatigue": "थकान स्तर",
        "mood": "मनोदशा",
        "notes": "टिप्पणियाँ / लक्षण",
        "submit": "चेक-इन सेव करें",
        "alerts": "रिकवरी अलर्ट",
        "weekly": "साप्ताहिक सारांश",
        "comparison": "नवीनतम और पिछला चेक-इन",
        "latest_entry": "नवीनतम चेक-इन",
        "previous_entry": "पिछला चेक-इन",
        "pain_change": "दर्द में बदलाव",
        "no_previous": "तुलना के लिए पर्याप्त रिकॉर्ड नहीं हैं।",
        "week_count": "पिछले 7 दिनों के चेक-इन",
        "avg_pain": "औसत दर्द",
        "high_fatigue": "अधिक थकान वाले चेक-इन",
        "trend": "साप्ताहिक दर्द ट्रेंड",
        "improving": "दर्द कम हो रहा है",
        "worsening": "दर्द बढ़ रहा है",
        "stable": "दर्द स्थिर है",
        "graph": "दर्द ट्रेंड ग्राफ",
        "history": "रिकवरी इतिहास",
        "doctor": "डॉक्टर रिपोर्ट",
        "date_col": "तारीख",
        "pain_col": "दर्द स्तर",
        "sleep_col": "नींद",
        "fatigue_col": "थकान",
        "mood_col": "मनोदशा",
        "notes_col": "टिप्पणियाँ",
        "no_records": "अभी कोई चेक-इन नहीं है।",
        "alert_pain": "पिछले चेक-इन की तुलना में दर्द बढ़ा है।",
        "alert_fatigue": "नवीनतम चेक-इन में अधिक थकान दर्ज है।",
        "good": "कोई प्रमुख रिकवरी अलर्ट नहीं है।",
        "poor": "खराब",
        "average": "औसत",
        "good_sleep": "अच्छी",
        "low": "कम",
        "medium": "मध्यम",
        "high": "अधिक",
        "happy": "खुश",
        "neutral": "सामान्य",
        "sad": "उदास",
        "print": "प्रिंट / PDF सेव करें",
        "back": "डैशबोर्ड पर वापस जाएँ",
        "report_title": "CareTimeline - डॉक्टर रिपोर्ट",
        "generated": "रिपोर्ट तैयार होने का समय",
        "disclaimer": "यह रिपोर्ट उपयोगकर्ता द्वारा दर्ज जानकारी दिखाती है। यह चिकित्सा निदान नहीं है।"
    }
}


# --------------------------------------------------
# GET LANGUAGE
# --------------------------------------------------

def get_language():
    language = request.args.get(
        "lang",
        request.form.get("lang", "en")
    )

    if language not in TRANSLATIONS:
        language = "en"

    return language


# --------------------------------------------------
# GET REPORTS
# --------------------------------------------------

def get_reports():
    conn = get_db()

    rows = conn.execute("""
        SELECT *
        FROM reports
        ORDER BY date DESC, id DESC
    """).fetchall()

    conn.close()

    return rows


# --------------------------------------------------
# WEEKLY SUMMARY
# --------------------------------------------------

def get_weekly_summary(reports):
    today = date.today()
    start_date = today - timedelta(days=6)

    weekly_reports = []

    for report in reports:
        try:
            report_date = datetime.strptime(
                report["date"][:10],
                "%Y-%m-%d"
            ).date()

            if start_date <= report_date <= today:
                weekly_reports.append(report)

        except (ValueError, TypeError):
            continue

    if weekly_reports:
        average_pain = round(
            mean([r["pain"] for r in weekly_reports]), 1
        )
    else:
        average_pain = 0

    high_fatigue = sum(
        1 for r in weekly_reports
        if r["fatigue"] == "High"
    )

    return {
        "count": len(weekly_reports),
        "average_pain": average_pain,
        "high_fatigue": high_fatigue
    }


# --------------------------------------------------
# LATEST VS PREVIOUS COMPARISON
# --------------------------------------------------

def get_comparison(reports):
    if len(reports) < 2:
        return None

    latest = reports[0]
    previous = reports[1]

    pain_change = latest["pain"] - previous["pain"]

    if pain_change < 0:
        trend = "improving"
    elif pain_change > 0:
        trend = "worsening"
    else:
        trend = "stable"

    return {
        "latest": latest,
        "previous": previous,
        "pain_change": pain_change,
        "trend": trend
    }


# --------------------------------------------------
# PAIN GRAPH
# --------------------------------------------------

def make_graph(reports):
    if not reports:
        return """
        <p>No graph data available yet.</p>
        """

    graph_reports = list(reversed(reports[-10:]))

    width = 600
    height = 250
    left = 50
    bottom = 200
    top = 20

    points = []

    for index, report in enumerate(graph_reports):
        if len(graph_reports) == 1:
            x = width / 2
        else:
            x = left + index * (
                (width - left - 20) / (len(graph_reports) - 1)
            )

        y = bottom - report["pain"] * 18

        points.append(f"{x},{y}")

    points_string = " ".join(points)

    circles = ""

    for index, report in enumerate(graph_reports):
        if len(graph_reports) == 1:
            x = width / 2
        else:
            x = left + index * (
                (width - left - 20) / (len(graph_reports) - 1)
            )

        y = bottom - report["pain"] * 18

        circles += f"""
        <circle cx="{x}" cy="{y}" r="5" fill="#2563eb"/>
        <text x="{x}" y="{y - 12}"
              text-anchor="middle"
              font-size="12">{report["pain"]}</text>
        """

    return f"""
    <svg viewBox="0 0 {width} {height}"
         width="100%"
         style="max-width:700px; background:#f8fafc; border-radius:12px;">

        <line x1="{left}" y1="{top}"
              x2="{left}" y2="{bottom}"
              stroke="#64748b"/>

        <line x1="{left}" y1="{bottom}"
              x2="{width-10}" y2="{bottom}"
              stroke="#64748b"/>

        <polyline points="{points_string}"
                  fill="none"
                  stroke="#2563eb"
                  stroke-width="3"/>

        {circles}

        <text x="10" y="25" font-size="12">10</text>
        <text x="20" y="110" font-size="12">5</text>
        <text x="25" y="200" font-size="12">0</text>

        <text x="300" y="235"
              text-anchor="middle"
              font-size="13">Check-in History</text>
    </svg>
    """

# --------------------------------------------------
# HTML DASHBOARD
# --------------------------------------------------

HTML = """
<!DOCTYPE html>
<html lang="{{ language }}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>CareTimeline | Recovery Dashboard</title>

    <style>
        :root {
            --navy: #16324f;
            --blue: #2563eb;
            --teal: #0f9f8f;
            --purple: #7667d8;
            --orange: #f59e0b;
            --bg: #f4f7fb;
            --surface: #ffffff;
            --text: #1e293b;
            --muted: #64748b;
            --border: #e5eaf2;
            --shadow: 0 8px 24px rgba(30, 55, 90, .07);
        }

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            background: var(--bg);
            color: var(--text);
            font-family: Inter, "Segoe UI", Arial, sans-serif;
        }

        .app-shell {
            display: flex;
            min-height: 100vh;
        }

        /* SIDEBAR */

        .sidebar {
            width: 245px;
            flex-shrink: 0;
            background: var(--navy);
            color: white;
            padding: 28px 18px;
            position: sticky;
            top: 0;
            height: 100vh;
        }

        .brand {
            font-size: 23px;
            font-weight: 800;
            letter-spacing: -.5px;
        }

        .brand span {
            color: #61d6c4;
        }

        .brand-sub {
            color: #b8c9db;
            font-size: 12px;
            margin-top: 7px;
        }

        .nav-label {
            color: #91a8bf;
            text-transform: uppercase;
            font-size: 11px;
            letter-spacing: 1.4px;
            margin: 34px 12px 12px;
        }

        .nav-link {
            display: block;
            padding: 12px 14px;
            margin: 5px 0;
            color: #e4edf7;
            text-decoration: none;
            border-radius: 10px;
            font-size: 14px;
        }

        .nav-link:hover,
        .nav-link.active {
            background: #294967;
            color: white;
        }

        .sidebar-note {
            font-size: 12px;
            line-height: 1.6;
            color: #b8c9db;
            border-top: 1px solid #34516d;
            margin-top: 35px;
            padding: 18px 10px;
        }

        /* MAIN AREA */

        .main {
            flex: 1;
            min-width: 0;
            padding: 30px clamp(16px, 4vw, 48px);
        }

        .topbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 18px;
            flex-wrap: wrap;
            margin-bottom: 26px;
        }

        .eyebrow {
            color: var(--teal);
            font-weight: 700;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1.4px;
        }

        h1 {
            margin: 7px 0 8px;
            font-size: clamp(25px, 3vw, 34px);
            color: var(--navy);
        }

        .subtitle {
            color: var(--muted);
            margin: 0;
        }

        /* LANGUAGE SELECTOR */

        .language-box {
            background: white;
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 12px 14px;
            min-width: 180px;
        }

        .language-box label {
            margin: 0 0 6px;
            font-size: 12px;
            color: var(--muted);
        }

        .language-box select {
            margin: 0;
            border: 0;
            padding: 5px 0;
        }

        /* PROFILE + STATS */

        .stats {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 18px;
            margin: 24px 0;
        }

        .stat {
            background: var(--surface);
            padding: 22px;
            border-radius: 16px;
            box-shadow: var(--shadow);
            border: 1px solid var(--border);
            position: relative;
        }

        .stat:before {
            content: "";
            position: absolute;
            left: 0;
            top: 18px;
            bottom: 18px;
            width: 4px;
            border-radius: 0 5px 5px 0;
            background: var(--blue);
        }

        .stat:nth-child(3):before {
            background: var(--orange);
        }

        .stat:nth-child(4):before {
            background: var(--teal);
        }

        .stat h3 {
            font-size: 13px;
            font-weight: 600;
            color: var(--muted);
            margin: 0 0 12px;
        }

        .stat h2 {
            font-size: 30px;
            margin: 0;
            color: var(--navy);
        }

        .profile-dashboard-card {
            background: linear-gradient(135deg, #16324f, #2563eb);
            color: white;
            padding: 22px;
            border-radius: 16px;
            box-shadow: var(--shadow);
            border: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            min-width: 0;
        }

        .profile-dashboard-card h3 {
            margin: 0 0 12px;
            font-size: 18px;
        }

        .profile-dashboard-card p {
            font-size: 13px;
            line-height: 1.6;
            color: #e0ecff;
        }

        .profile-dashboard-card a {
            display: inline-block;
            background: white;
            color: #16324f;
            padding: 11px 15px;
            border-radius: 9px;
            text-decoration: none;
            margin-top: 12px;
        }

        /* TWO COLUMN DASHBOARD */

        .dashboard-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 20px;
            align-items: start;
        }

        .dashboard-grid .card {
            margin: 0;
            min-width: 0;
        }

        .full-width {
            grid-column: 1 / -1;
        }

        /* CARDS */

        .card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 25px;
            margin: 20px 0;
            box-shadow: var(--shadow);
        }

        .card h2 {
            margin: 0 0 20px;
            font-size: 20px;
            color: var(--navy);
        }

        .card h2:after {
            content: "";
            display: block;
            width: 38px;
            height: 3px;
            border-radius: 3px;
            background: var(--teal);
            margin-top: 10px;
        }

        /* FORMS */

        label {
            display: block;
            margin: 15px 0 7px;
            font-weight: 600;
            font-size: 13px;
        }

        input,
        select,
        textarea {
            width: 100%;
            padding: 12px 13px;
            border: 1px solid #d6deea;
            border-radius: 9px;
            background: #fbfcfe;
            color: var(--text);
            font: inherit;
        }

        input:focus,
        select:focus,
        textarea:focus {
            outline: 2px solid #bfdbfe;
            border-color: var(--blue);
        }

        button {
            background: var(--blue);
            color: white;
            padding: 12px 20px;
            margin-top: 18px;
            border: none;
            border-radius: 9px;
            cursor: pointer;
            font-size: 15px;
            font-weight: 700;
        }

        button:hover {
            background: #1d4ed8;
        }

        /* SUMMARY CARDS */

        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
            gap: 15px;
        }

        .smallcard {
            background: #f5f8ff;
            border: 1px solid #e4ebfa;
            padding: 18px;
            border-radius: 12px;
            min-width: 0;
        }

        .smallcard h3 {
            color: var(--muted);
            font-size: 13px;
            margin: 0 0 12px;
        }

        .smallcard h2 {
            color: var(--blue);
            margin: 0 0 10px;
        }

        /* ALERTS */

        .alert {
            background: #fff8eb;
            border: 1px solid #fde3b1;
            border-left: 5px solid var(--orange);
            padding: 14px;
            margin: 10px 0;
            border-radius: 9px;
        }

        .success {
            background: #edfcf7;
            border: 1px solid #c8f3e4;
            border-left: 5px solid var(--teal);
            padding: 14px;
            margin: 10px 0;
            border-radius: 9px;
        }

        /* HISTORY TABLE */

        .table-wrap {
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            min-width: 650px;
        }

        th,
        td {
            padding: 13px 12px;
            border-bottom: 1px solid var(--border);
            text-align: left;
            word-break: break-word;
            font-size: 13px;
        }

        th {
            background: #f1f5fb;
            color: var(--navy);
            font-size: 12px;
            text-transform: uppercase;
        }

        tr:hover td {
            background: #fafcff;
        }

        a {
            color: var(--blue);
            font-weight: 600;
        }

        .report-link {
            display: inline-block;
            padding: 12px 16px;
            border-radius: 9px;
            background: #edf4ff;
            text-decoration: none;
        }

        .footer {
            text-align: center;
            color: var(--muted);
            font-size: 12px;
            padding: 25px 0 10px;
        }

        /* TABLET */

        @media (max-width: 1100px) {
            .stats {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
        }

        /* MOBILE */

        @media (max-width: 850px) {
            .sidebar {
                width: 190px;
                padding: 22px 12px;
            }

            .dashboard-grid {
                grid-template-columns: 1fr;
            }

            .full-width {
                grid-column: auto;
            }

            .main {
                padding: 22px 16px;
            }
        }

        @media (max-width: 620px) {
            .app-shell {
                display: block;
                .stats {
    grid-template-columns: 1fr;
    gap: 12px;
}

.stat {
    padding: 18px;
}

.topbar {
    align-items: flex-start;
}

.language-box {
    width: 100%;
}

input,
select,
textarea,
button {
    max-width: 100%;
}
            }

            .sidebar {
                width: 100%;
                height: auto;
                position: static;
                padding: 16px;
            }

            .brand {
                font-size: 20px;
            }

            .nav-label,
            .sidebar-note {
                display: none;
            }

            .nav-link {
                display: inline-block;
                padding: 8px 10px;
                margin: 8px 3px 0 0;
                font-size: 12px;
            }

            .main {
                padding: 18px 12px;
            }

            .card {
                padding: 18px;
            }

            .topbar {
                align-items: stretch;
            }

            .language-box {
                width: 100%;
            }

            .stats {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>

<body>

<div class="app-shell">

    <aside class="sidebar">

        <div class="brand">Care<span>Timeline</span></div>

        <div class="brand-sub">Patient recovery companion</div>

        <div class="nav-label">Workspace</div>

        <a class="nav-link active" href="#overview">▦ &nbsp; Dashboard Overview</a>
        <a class="nav-link" href="#checkin">＋ &nbsp; Daily Check-in</a>
        <a class="nav-link" href="#alerts">♡ &nbsp; Recovery Alerts</a>
        <a class="nav-link" href="#weekly">▤ &nbsp; Weekly Summary</a>
        <a class="nav-link" href="#graph">⌁ &nbsp; Pain Trend Graph</a>
        <a class="nav-link" href="#history">◷ &nbsp; Recovery History</a>
        <a class="nav-link" href="/patient-profile">👤 &nbsp; Patient Profile</a>
        <a class="nav-link" href="#doctor">▧ &nbsp; Doctor Report</a>

        <div class="sidebar-note">
            Track daily observations and share a clear recovery history with your care team.
        </div>

    </aside>

    <main class="main">

        <!-- HEADER -->

        <header class="topbar" id="overview">

            <div>
                <div class="eyebrow">Recovery monitoring</div>
                <h1>{{ T["title"] }}</h1>
                <p class="subtitle">{{ T["subtitle"] }}</p>
            </div>

            <div class="language-box">

                <form method="GET">

                    <label>Language / భాష / भाषा</label>

                    <select name="lang" onchange="this.form.submit()">
                        <option value="en" {% if language == "en" %}selected{% endif %}>English</option>
                        <option value="te" {% if language == "te" %}selected{% endif %}>తెలుగు</option>
                        <option value="hi" {% if language == "hi" %}selected{% endif %}>हिन्दी</option>
                    </select>

                </form>

            </div>

        </header>

        <!-- PROFILE + DASHBOARD STATS -->

        <section class="stats">

            <div class="profile-dashboard-card">

                <div>
                    <h3>👤 Patient Profile</h3>
                    <p>
                        View and manage patient details, recovery information,
                        and care preferences.
                    </p>
                </div>

                <a href="/patient-profile">Open Patient Profile →</a>

            </div>

            <div class="stat">
                <h3>{{ T["total"] }}</h3>
                <h2>{{ total }}</h2>
            </div>

            <div class="stat">
                <h3>{{ T["latest_pain"] }}</h3>
                <h2>{{ latest_pain }}/10</h2>
            </div>

            <div class="stat">
                <h3>{{ T["latest_mood"] }}</h3>
                <h2>{{ latest_mood }}</h2>
            </div>

        </section>

        <!-- TWO COLUMN DASHBOARD -->

        <div class="dashboard-grid">

            <!-- DAILY CHECK-IN -->

            <section class="card" id="checkin">

                <h2>{{ T["checkin"] }}</h2>

                <form method="POST" action="/save">

                    <input type="hidden" name="lang" value="{{ language }}">

                    <label>{{ T["date"] }}</label>
                    <input type="date" name="date" value="{{ today }}" required>

                    <label>{{ T["pain"] }}</label>
                    <input type="number" name="pain" min="0" max="10" value="0" required>

                    <label>{{ T["sleep"] }}</label>

                    <select name="sleep" required>
                        <option value="Poor">{{ T["poor"] }}</option>
                        <option value="Average">{{ T["average"] }}</option>
                        <option value="Good">{{ T["good_sleep"] }}</option>
                    </select>

                    <label>{{ T["fatigue"] }}</label>

                    <select name="fatigue" required>
                        <option value="Low">{{ T["low"] }}</option>
                        <option value="Medium">{{ T["medium"] }}</option>
                        <option value="High">{{ T["high"] }}</option>
                    </select>

                    <label>{{ T["mood"] }}</label>

                    <select name="mood" required>
                        <option value="Sad">{{ T["sad"] }}</option>
                        <option value="Neutral">{{ T["neutral"] }}</option>
                        <option value="Happy">{{ T["happy"] }}</option>
                    </select>

                    <label>{{ T["notes"] }}</label>

                    <textarea name="notes" rows="4" placeholder="Enter daily observations..."></textarea>

                    <button type="submit">{{ T["submit"] }}</button>

                </form>

            </section>

            <!-- RECOVERY ALERTS -->

            <section class="card" id="alerts">

                <h2>{{ T["alerts"] }}</h2>

                {% if alerts %}

                    {% for alert in alerts %}
                        <div class="alert">{{ alert }}</div>
                    {% endfor %}

                {% else %}

                    <div class="success">{{ T["good"] }}</div>

                {% endif %}

            </section>

            <!-- WEEKLY SUMMARY -->

            <section class="card" id="weekly">

                <h2>{{ T["weekly"] }}</h2>

                <div class="grid">

                    <div class="smallcard">
                        <h3>{{ T["week_count"] }}</h3>
                        <h2>{{ weekly_summary["count"] }}</h2>
                    </div>

                    <div class="smallcard">
                        <h3>{{ T["avg_pain"] }}</h3>
                        <h2>{{ weekly_summary["average_pain"] }}/10</h2>
                    </div>

                    <div class="smallcard">
                        <h3>{{ T["high_fatigue"] }}</h3>
                        <h2>{{ weekly_summary["high_fatigue"] }}</h2>
                    </div>

                </div>

            </section>

            <!-- LATEST VS PREVIOUS COMPARISON -->

            <section class="card">

                <h2>{{ T["comparison"] }}</h2>

                {% if comparison %}

                    <div class="grid">

                        <div class="smallcard">
                            <h3>{{ T["latest_entry"] }}</h3>
                            <p>{{ comparison["latest"]["date"] }}</p>
                            <h2>{{ comparison["latest"]["pain"] }}/10</h2>
                            <p>{{ comparison["latest"]["mood"] }}</p>
                        </div>

                        <div class="smallcard">
                            <h3>{{ T["previous_entry"] }}</h3>
                            <p>{{ comparison["previous"]["date"] }}</p>
                            <h2>{{ comparison["previous"]["pain"] }}/10</h2>
                            <p>{{ comparison["previous"]["mood"] }}</p>
                        </div>

                        <div class="smallcard">
                            <h3>{{ T["pain_change"] }}</h3>

                            <h2>
                                {% if comparison["pain_change"] > 0 %}
                                    +{{ comparison["pain_change"] }}
                                {% else %}
                                    {{ comparison["pain_change"] }}
                                {% endif %}
                            </h2>

                            <p>{{ T[comparison["trend"]] }}</p>
                        </div>

                    </div>

                {% else %}

                    <p>{{ T["no_previous"] }}</p>

                {% endif %}

            </section>

            <!-- PAIN TREND GRAPH -->

            <section class="card" id="graph">

                <h2>{{ T["graph"] }}</h2>

                {{ graph|safe }}

                <p class="subtitle">Pain scale: 0 to 10</p>

            </section>

            <!-- DOCTOR REPORT -->

            <section class="card" id="doctor">

                <h2>{{ T["doctor"] }}</h2>

                <a class="report-link" href="/doctor-report?lang={{ language }}">
                    {{ T["doctor"] }} &nbsp; →
                </a>

            </section>

            <!-- RECOVERY HISTORY -->

            <section class="card full-width" id="history">

                <h2>{{ T["history"] }}</h2>

                {% if reports %}

                    <div class="table-wrap">

                        <table>

                            <tr>
                                <th>{{ T["date_col"] }}</th>
                                <th>{{ T["pain_col"] }}</th>
                                <th>{{ T["sleep_col"] }}</th>
                                <th>{{ T["fatigue_col"] }}</th>
                                <th>{{ T["mood_col"] }}</th>
                                <th>{{ T["notes_col"] }}</th>
                            </tr>

                            {% for report in reports %}

                                <tr>
                                    <td>{{ report["date"] }}</td>
                                    <td>{{ report["pain"] }}/10</td>
                                    <td>{{ T[report["sleep"].lower()] }}</td>
                                    <td>{{ T[report["fatigue"].lower()] }}</td>
                                    <td>{{ T[report["mood"].lower()] }}</td>
                                    <td>{{ report["notes"] or "-" }}</td>
                                </tr>

                            {% endfor %}

                        </table>

                    </div>

                {% else %}

                    <p>{{ T["no_records"] }}</p>

                {% endif %}

            </section>

        </div>

        <!-- FOOTER -->

        <div class="footer">
            CareTimeline • Recovery tracking prototype • Not a medical diagnosis
        </div>

    </main>

</div>

</body>
</html>
"""


# --------------------------------------------------
# DASHBOARD ROUTE
# --------------------------------------------------

@app.route("/")
def home():

    language = get_language()
    T = TRANSLATIONS[language]

    reports = get_reports()
    total = len(reports)

    latest_pain = 0
    latest_mood = T["neutral"]

    if reports:

        latest_pain = reports[0]["pain"]

        mood_key = reports[0]["mood"].lower()

        if mood_key in T:
            latest_mood = T[mood_key]
        else:
            latest_mood = reports[0]["mood"]

    # ALERTS

    alerts = []

    if len(reports) >= 2:

        latest = reports[0]
        previous = reports[1]

        if latest["pain"] - previous["pain"] >= 2:
            alerts.append(T["alert_pain"])

    if reports and reports[0]["fatigue"] == "High":
        alerts.append(T["alert_fatigue"])
    # PATIENT PROFILE

    patient = {}

    try:
        conn = sqlite3.connect("caretimeline.db")
        conn.row_factory = sqlite3.Row

        patient_data = conn.execute(
            "SELECT * FROM patient_profile WHERE id = 1"
        ).fetchone()

        if patient_data:
            patient = dict(patient_data)

        conn.close()

    except Exception as e:
        print("Patient profile loading error:", e)
    # WEEKLY SUMMARY

    weekly_summary = get_weekly_summary(reports)

    # COMPARISON

    comparison = get_comparison(reports)

    # GRAPH

    graph = make_graph(reports)

    # RENDER DASHBOARD

    return render_template_string(
        HTML,
        T=T,
        patient=patient,
        reports=reports,
        total=total,
        latest_pain=latest_pain,
        latest_mood=latest_mood,
        alerts=alerts,
        language=language,
        weekly_summary=weekly_summary,
        comparison=comparison,
        graph=graph,
        today=date.today().isoformat()
    )


# --------------------------------------------------
# SAVE CHECK-IN ROUTE
# --------------------------------------------------

@app.route("/save", methods=["POST"])
def save_report():

    language = get_language()

    report_date = request.form.get("date")
    pain = request.form.get("pain")
    sleep = request.form.get("sleep")
    fatigue = request.form.get("fatigue")
    mood = request.form.get("mood")
    notes = request.form.get("notes", "")

    # VALIDATION

    try:
        pain = int(pain)

        if pain < 0 or pain > 10:
            return "Pain must be between 0 and 10.", 400

    except (ValueError, TypeError):
        return "Invalid pain value.", 400

    try:
        datetime.strptime(report_date, "%Y-%m-%d")
    except (ValueError, TypeError):
        return "Invalid date.", 400

    if sleep not in ["Poor", "Average", "Good"]:
        return "Invalid sleep value.", 400

    if fatigue not in ["Low", "Medium", "High"]:
        return "Invalid fatigue value.", 400

    if mood not in ["Sad", "Neutral", "Happy"]:
        return "Invalid mood value.", 400

    # SAVE TO DATABASE

    conn = get_db()

    conn.execute("""
        INSERT INTO reports
        (date, pain, sleep, fatigue, mood, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        report_date,
        pain,
        sleep,
        fatigue,
        mood,
        notes
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("home", lang=language))


# --------------------------------------------------
# DOCTOR REPORT ROUTE
# --------------------------------------------------

@app.route("/doctor-report")
def doctor_report():

    language = get_language()
    T = TRANSLATIONS[language]

    reports = get_reports()

    generated_date = datetime.now().strftime("%Y-%m-%d %H:%M")

    report_html = """
    <!DOCTYPE html>
    <html>
    <head>

        <title>{{ T["report_title"] }}</title>

        <style>

            body {
                font-family: Arial, sans-serif;
                margin: 30px;
                color: #1e293b;
            }

            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }

            th, td {
                border: 1px solid #cbd5e1;
                padding: 10px;
                text-align: left;
            }

            th {
                background: #dbeafe;
            }

            button {
                padding: 12px 20px;
                background: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                cursor: pointer;
            }

            @media print {
                button {
                    display: none;
                }
            }

        </style>

    </head>

    <body>

        <h1>{{ T["report_title"] }}</h1>

        <p>{{ T["generated"] }}: {{ generated_date }}</p>

        <table>

            <tr>
                <th>{{ T["date_col"] }}</th>
                <th>{{ T["pain_col"] }}</th>
                <th>{{ T["sleep_col"] }}</th>
                <th>{{ T["fatigue_col"] }}</th>
                <th>{{ T["mood_col"] }}</th>
                <th>{{ T["notes_col"] }}</th>
            </tr>

            {% for report in reports %}

            <tr>

                <td>{{ report["date"] }}</td>
                <td>{{ report["pain"] }}/10</td>
                <td>{{ T[report["sleep"].lower()] }}</td>
                <td>{{ T[report["fatigue"].lower()] }}</td>
                <td>{{ T[report["mood"].lower()] }}</td>
                <td>{{ report["notes"] or "-" }}</td>

            </tr>

            {% endfor %}

        </table>

        <p>{{ T["disclaimer"] }}</p>

        <button onclick="window.print()">
            {{ T["print"] }}
        </button>

        <p>
            <a href="/?lang={{ language }}">
                {{ T["back"] }}
            </a>
        </p>

    </body>
    </html>
    """

    return render_template_string(
        report_html,
        T=T,
        reports=reports,
        language=language,
        generated_date=generated_date
    )


# --------------------------------------------------
# START APPLICATION
# --------------------------------------------------

init_db()

if __name__ == "__main__":

    print("CareTimeLine is starting...")
    print("Open your browser at http://127.0.0.1:5000")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )