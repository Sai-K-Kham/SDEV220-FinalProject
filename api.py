from flask import Flask, request, jsonify
import sqlite3
import os

DB_PATH = "scheduler.db"

app = Flask(__name__)


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# USER REGISTRATION
@app.route("/register", methods=["POST"])
def register():
    data = request.json or {}

    required = [
        "first_name", "last_name", "username",
        "address", "phone", "password", "confirm_password"
    ]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Missing field: {field}"}), 400

    if data["password"] != data["confirm_password"]:
        return jsonify({"error": "Passwords do not match"}), 400

    try:
        conn = get_conn()
        conn.execute("""
            INSERT INTO user_profiles
            (first_name, last_name, username, address, phone, password)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data["first_name"],
            data["last_name"],
            data["username"],
            data["address"],
            data["phone"],
            data["password"]
        ))
        conn.commit()
        conn.close()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username already taken"}), 400

    return jsonify({"success": True}), 201


# LOGIN
@app.route("/login", methods=["POST"])
def login():
    data = request.json or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    conn = get_conn()
    cur = conn.execute("""
        SELECT id, first_name, last_name, username
        FROM user_profiles
        WHERE username=? AND password=?
    """, (username, password))
    row = cur.fetchone()
    conn.close()

    if not row:
        return jsonify({"error": "Invalid username or password"}), 401

    return jsonify({
        "id": row["id"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "username": row["username"]
    }), 200


# WEEKS
@app.route("/weeks", methods=["POST"])
def create_week():
    data = request.json or {}
    week_start = data.get("week_start")
    deadline = data.get("finalization_deadline")

    if not week_start or not deadline:
        return jsonify({"error": "Missing week_start or finalization_deadline"}), 400

    conn = get_conn()
    conn.execute("""
        INSERT INTO weeks (week_start, finalization_deadline)
        VALUES (?, ?)
    """, (week_start, deadline))
    conn.commit()
    conn.close()

    return jsonify({"success": True}), 201


@app.route("/weeks", methods=["GET"])
def get_weeks():
    conn = get_conn()
    cur = conn.execute("SELECT * FROM weeks ORDER BY id DESC")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows), 200


# SITES
@app.route("/sites", methods=["GET"])
def get_sites():
    conn = get_conn()
    cur = conn.execute("SELECT * FROM sites ORDER BY site_name")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows), 200


# SHIFTS
@app.route("/shifts", methods=["POST"])
def create_shift():
    data = request.json or {}

    required = ["week_id", "site_id", "date", "start_time", "end_time", "max_volunteers"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Missing field: {field}"}), 400

    conn = get_conn()
    conn.execute("""
        INSERT INTO shifts (week_id, site_id, date, start_time, end_time, max_volunteers)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        data["week_id"],
        data["site_id"],
        data["date"],
        data["start_time"],
        data["end_time"],
        data["max_volunteers"]
    ))
    conn.commit()
    conn.close()

    return jsonify({"success": True}), 201


@app.route("/weeks/<int:week_id>/shifts", methods=["GET"])
def get_shifts_for_week(week_id):
    conn = get_conn()
    cur = conn.execute("""
        SELECT shifts.*, sites.site_name
        FROM shifts
        JOIN sites ON shifts.site_id = sites.id
        WHERE week_id=?
        ORDER BY date, start_time
    """, (week_id,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows), 200


# SHIFT SIGNUPS (original)
@app.route("/shifts/<int:shift_id>/signups", methods=["POST"])
def signup_for_shift(shift_id):
    data = request.json or {}
    volunteer_id = data.get("volunteer_id")

    if not volunteer_id:
        return jsonify({"error": "Missing volunteer_id"}), 400

    conn = get_conn()

    cur = conn.execute("""
        SELECT COUNT(shift_signups.id) AS count, max_volunteers
        FROM shifts
        LEFT JOIN shift_signups ON shifts.id = shift_signups.shift_id
        WHERE shifts.id=?
    """, (shift_id,))
    row = cur.fetchone()

    if row["count"] >= row["max_volunteers"]:
        conn.close()
        return jsonify({"error": "Shift is full"}), 400

    conn.execute("""
        INSERT INTO shift_signups (shift_id, volunteer_id, status)
        VALUES (?, ?, 'pending')
    """, (shift_id, volunteer_id))
    conn.commit()
    conn.close()

    return jsonify({"success": True}), 201


# SHIFT REQUESTS (volunteer GUI)
@app.route("/shift_requests", methods=["POST"])
def create_shift_request():
    data = request.json or {}
    volunteer_id = data.get("volunteer_id")
    shift_id = data.get("shift_id")
    status = data.get("status", "pending")

    if not volunteer_id or not shift_id:
        return jsonify({"error": "volunteer_id and shift_id are required"}), 400

    conn = get_conn()

    cur = conn.execute("""
        SELECT COUNT(shift_signups.id) AS count, max_volunteers
        FROM shifts
        LEFT JOIN shift_signups ON shifts.id = shift_signups.shift_id
        WHERE shifts.id=?
    """, (shift_id,))
    row = cur.fetchone()

    if row["count"] >= row["max_volunteers"]:
        conn.close()
        return jsonify({"error": "Shift is full"}), 400

    conn.execute("""
        INSERT INTO shift_signups (shift_id, volunteer_id, status)
        VALUES (?, ?, ?)
    """, (shift_id, volunteer_id, status))
    conn.commit()
    conn.close()

    return jsonify({"success": True}), 201


# APPROVE SIGNUP (now updates weekly_hours)
@app.route("/signups/<int:signup_id>/approve", methods=["POST"])
def approve_signup(signup_id):
    conn = get_conn()

    conn.execute("""
        UPDATE shift_signups
        SET status='approved'
        WHERE id=?
    """, (signup_id,))

    cur = conn.execute("""
        SELECT shift_signups.volunteer_id,
               shifts.week_id,
               shifts.date,
               shifts.start_time,
               shifts.end_time
        FROM shift_signups
        JOIN shifts ON shift_signups.shift_id = shifts.id
        WHERE shift_signups.id=?
    """, (signup_id,))
    row = cur.fetchone()

    volunteer_id = row["volunteer_id"]
    week_id = row["week_id"]

    cur = conn.execute("""
        SELECT (julianday(date || ' ' || end_time) -
                julianday(date || ' ' || start_time)) * 24 AS hours
        FROM shifts
        WHERE week_id=? AND date=? AND start_time=? AND end_time=?
    """, (week_id, row["date"], row["start_time"], row["end_time"]))
    hours = cur.fetchone()["hours"] or 0

    cur = conn.execute("""
        SELECT id, total_hours
        FROM weekly_hours
        WHERE volunteer_id=? AND week_id=?
    """, (volunteer_id, week_id))
    existing = cur.fetchone()

    if existing:
        conn.execute("""
            UPDATE weekly_hours
            SET total_hours = total_hours + ?
            WHERE id=?
        """, (hours, existing["id"]))
    else:
        conn.execute("""
            INSERT INTO weekly_hours (volunteer_id, week_id, total_hours)
            VALUES (?, ?, ?)
        """, (volunteer_id, week_id, hours))

    conn.commit()
    conn.close()

    return jsonify({"success": True}), 200


# CHANGE REQUESTS
@app.route("/change_requests", methods=["POST"])
def submit_change_request():
    data = request.json or {}

    if "change_type" in data:
        required = ["volunteer_id", "change_type", "from_shift_id"]
        for field in required:
            if not data.get(field):
                return jsonify({"error": f"Missing field: {field}"}), 400

        change_type = data["change_type"]
        from_shift_id = data["from_shift_id"]
        to_shift_id = data.get("to_shift_id")
        new_start_time = data.get("new_start_time")
        new_end_time = data.get("new_end_time")
        reason = data.get("reason")

    else:
        if not data.get("volunteer_id") or not data.get("shift_id") or not data.get("reason"):
            return jsonify({"error": "volunteer_id, shift_id, and reason are required"}), 400

        change_type = "general"
        from_shift_id = data["shift_id"]
        to_shift_id = None
        new_start_time = None
        new_end_time = None
        reason = data["reason"]

    conn = get_conn()
    conn.execute("""
        INSERT INTO change_requests
        (volunteer_id, change_type, from_shift_id, to_shift_id,
         new_start_time, new_end_time, reason, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'pending')
    """, (
        data["volunteer_id"],
        change_type,
        from_shift_id,
        to_shift_id,
        new_start_time,
        new_end_time,
        reason
    ))
    conn.commit()
    conn.close()

    return jsonify({"success": True}), 201


@app.route("/change_requests/<int:req_id>/approve", methods=["POST"])
def approve_change_request(req_id):
    conn = get_conn()
    conn.execute("""
        UPDATE change_requests
        SET status='approved'
        WHERE id=?
    """, (req_id,))
    conn.commit()
    conn.close()
    return jsonify({"success": True}), 200


# WEEKLY HOURS (volunteer GUI)
@app.route("/volunteers/<int:volunteer_id>/hours", methods=["GET"])
def get_hours(volunteer_id):
    week_id = request.args.get("week_id", type=int)
    if not week_id:
        return jsonify({"error": "week_id query parameter is required"}), 400

    conn = get_conn()
    cur = conn.execute("""
        SELECT total_hours
        FROM weekly_hours
        WHERE volunteer_id=? AND week_id=?
    """, (volunteer_id, week_id))
    row = cur.fetchone()
    conn.close()

    return jsonify({"total_hours": row["total_hours"] if row else 0}), 200


# APPROVED SHIFTS
@app.route("/volunteers/<int:volunteer_id>/approved_shifts", methods=["GET"])
def get_approved_shifts(volunteer_id):
    conn = get_conn()
    cur = conn.execute("""
        SELECT
            shifts.id AS shift_id,
            shifts.date,
            shifts.start_time,
            shifts.end_time,
            shifts.site_id,
            weeks.week_start
        FROM shift_signups
        JOIN shifts ON shift_signups.shift_id = shifts.id
        JOIN weeks ON shifts.week_id = weeks.id
        WHERE shift_signups.volunteer_id=?
          AND shift_signups.status='approved'
        ORDER BY shifts.date, shifts.start_time
    """, (volunteer_id,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows), 200


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    app.run(debug=True)