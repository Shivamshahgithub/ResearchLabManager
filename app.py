from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import date

DB_PATH = "research_lab.db"

app = Flask(__name__)
app.secret_key = "super-secret-key"  # needed for flash messages


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


# ---------- HOME / NAV ----------

@app.route("/")
def index():
    return render_template("index.html", active_page="home")


# ========== 1. PROJECT & MEMBER MANAGEMENT ==========

# ---- MEMBERS LIST ----
@app.route("/members")
def members():
    conn = get_db()
    members = conn.execute("""
        SELECT m.MID, m.NAME, m.JOINDATE, m.MTYPE, m.MENTOR,
               mentor.NAME AS mentor_name
        FROM LAB_MEMBER m
        LEFT JOIN LAB_MEMBER mentor ON m.MENTOR = mentor.MID
        ORDER BY m.MID;
    """).fetchall()
    conn.close()
    return render_template("members.html", members=members, active_page="members")


# ---- ADD / EDIT MEMBER ----
@app.route("/members/add", methods=["GET", "POST"])
@app.route("/members/edit/<int:mid>", methods=["GET", "POST"])
def add_or_edit_member(mid=None):
    conn = get_db()
    member = None

    if mid is not None:
        member = conn.execute("SELECT * FROM LAB_MEMBER WHERE MID = ?;", (mid,)).fetchone()
        if not member:
            conn.close()
            flash("Member not found.", "error")
            return redirect(url_for("members"))

    if request.method == "POST":
        name = request.form["name"]
        join_date = request.form["join_date"]
        mtype = request.form["mtype"]
        mentor = request.form.get("mentor")
        mentor_val = int(mentor) if mentor and mentor.strip() else None

        # If editing
        if member:
            conn.execute("""
                UPDATE LAB_MEMBER
                SET NAME = ?, JOINDATE = ?, MTYPE = ?, MENTOR = ?
                WHERE MID = ?;
            """, (name, join_date, mtype, mentor_val, mid))
            flash("Member updated successfully.", "success")
        else:
            conn.execute("""
                INSERT INTO LAB_MEMBER (NAME, JOINDATE, MTYPE, MENTOR)
                VALUES (?, ?, ?, ?);
            """, (name, join_date, mtype, mentor_val))
            flash("Member added successfully.", "success")

        conn.commit()
        conn.close()
        return redirect(url_for("members"))

    # For GET, load possible mentors list (everyone except self)
    mentors = conn.execute("SELECT MID, NAME FROM LAB_MEMBER ORDER BY NAME;").fetchall()
    conn.close()
    return render_template(
        "add_member.html",
        member=member,
        mentors=mentors,
        active_page="members"
    )


# ---- DELETE MEMBER ----
@app.route("/members/delete/<int:mid>", methods=["POST"])
def delete_member(mid):
    conn = get_db()

    # Prevent deleting a leader of a project
    leader_count = conn.execute("SELECT COUNT(*) AS c FROM PROJECT WHERE LEADER = ?;", (mid,)).fetchone()["c"]
    if leader_count > 0:
        conn.close()
        flash("Cannot delete member: they are a project leader.", "error")
        return redirect(url_for("members"))

    # Remove related rows first
    conn.execute("DELETE FROM PUBLISHES WHERE MID = ?;", (mid,))
    conn.execute("DELETE FROM USES WHERE MID = ?;", (mid,))
    conn.execute("DELETE FROM WORKS WHERE MID = ?;", (mid,))

    # Clear them as mentor for others
    conn.execute("UPDATE LAB_MEMBER SET MENTOR = NULL WHERE MENTOR = ?;", (mid,))

    # Remove subtype rows
    conn.execute("DELETE FROM FACULTY WHERE MID = ?;", (mid,))
    conn.execute("DELETE FROM STUDENT WHERE MID = ?;", (mid,))
    conn.execute("DELETE FROM COLLABORATOR WHERE MID = ?;", (mid,))

    conn.execute("DELETE FROM LAB_MEMBER WHERE MID = ?;", (mid,))
    conn.commit()
    conn.close()
    flash("Member deleted.", "success")
    return redirect(url_for("members"))


# ---- PROJECTS LIST ----
@app.route("/projects")
def projects():
    conn = get_db()
    projects = conn.execute("""
        SELECT p.PID, p.TITLE, p.SDATE, p.EDATE, p.EDURATION,
               p.LEADER, m.NAME AS leader_name,
               COALESCE(p.STATUS, '') AS STATUS
        FROM PROJECT p
        LEFT JOIN LAB_MEMBER m ON p.LEADER = m.MID
        ORDER BY p.PID;
    """).fetchall()
    conn.close()
    return render_template("projects.html", projects=projects, active_page="projects")


# ---- ADD / EDIT PROJECT ----
@app.route("/projects/add", methods=["GET", "POST"])
@app.route("/projects/edit/<int:pid>", methods=["GET", "POST"])
def add_or_edit_project(pid=None):
    conn = get_db()
    project = None

    if pid is not None:
        project = conn.execute("SELECT * FROM PROJECT WHERE PID = ?;", (pid,)).fetchone()
        if not project:
            conn.close()
            flash("Project not found.", "error")
            return redirect(url_for("projects"))

    # Load faculty as potential leaders
    faculty = conn.execute("""
        SELECT f.MID, m.NAME
        FROM FACULTY f
        JOIN LAB_MEMBER m ON f.MID = m.MID
        ORDER BY m.NAME;
    """).fetchall()

    if request.method == "POST":
        title = request.form["title"]
        sdate = request.form["sdate"]
        edate = request.form.get("edate") or None
        eduration = request.form.get("eduration") or None
        status = request.form.get("status") or "active"
        leader_id = int(request.form["leader_id"])

        if project:
            conn.execute("""
                UPDATE PROJECT
                SET TITLE = ?, SDATE = ?, EDATE = ?, EDURATION = ?, STATUS = ?, LEADER = ?
                WHERE PID = ?;
            """, (title, sdate, edate, eduration, status, leader_id, pid))
            flash("Project updated.", "success")
        else:
            conn.execute("""
                INSERT INTO PROJECT (TITLE, SDATE, EDATE, EDURATION, STATUS, LEADER)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (title, sdate, edate, eduration, status, leader_id))
            flash("Project added.", "success")

        conn.commit()
        conn.close()
        return redirect(url_for("projects"))

    conn.close()
    return render_template(
        "projects.html",
        edit_project=project,
        faculty=faculty,
        active_page="projects"
    )


# ---- DELETE PROJECT ----
@app.route("/projects/delete/<int:pid>", methods=["POST"])
def delete_project(pid):
    conn = get_db()
    conn.execute("DELETE FROM WORKS WHERE PID = ?;", (pid,))
    conn.execute("DELETE FROM FUNDS WHERE PID = ?;", (pid,))
    conn.execute("DELETE FROM PROJECT WHERE PID = ?;", (pid,))
    conn.commit()
    conn.close()
    flash("Project deleted.", "success")
    return redirect(url_for("projects"))


# ========== 2. MENTORSHIP (using MENTOR column) ==========

@app.route("/mentorship", methods=["GET", "POST"])
def mentorship():
    conn = get_db()

    if request.method == "POST":
        mentor_id = int(request.form["mentor_id"])
        mentee_id = int(request.form["mentee_id"])

        # Cannot mentor themselves
        if mentor_id == mentee_id:
            flash("A member cannot mentor themselves.", "error")
        else:
            # Types
            mt = conn.execute("SELECT MTYPE FROM LAB_MEMBER WHERE MID = ?;", (mentor_id,)).fetchone()
            nt = conn.execute("SELECT MTYPE FROM LAB_MEMBER WHERE MID = ?;", (mentee_id,)).fetchone()
            if not mt or not nt:
                flash("Invalid mentor or mentee.", "error")
            else:
                mentor_type = mt["MTYPE"].lower()
                mentee_type = nt["MTYPE"].lower()

                # students cannot mentor faculty
                if mentor_type == "student" and mentee_type == "faculty":
                    flash("Students cannot mentor faculty members.", "error")
                else:
                    # mentee cannot have more than one mentor
                    existing = conn.execute("SELECT MENTOR FROM LAB_MEMBER WHERE MID = ?;", (mentee_id,)).fetchone()
                    if existing and existing["MENTOR"]:
                        flash("This mentee already has a mentor.", "error")
                    else:
                        conn.execute("UPDATE LAB_MEMBER SET MENTOR = ? WHERE MID = ?;",
                                     (mentor_id, mentee_id))
                        conn.commit()
                        flash("Mentorship assigned.", "success")

    mentors = conn.execute("SELECT MID, NAME FROM LAB_MEMBER ORDER BY NAME;").fetchall()
    mentees = mentors  # same list

    pairs = conn.execute("""
        SELECT mentee.MID AS mentee_id, mentee.NAME AS mentee_name,
               mentor.MID AS mentor_id, mentor.NAME AS mentor_name
        FROM LAB_MEMBER mentee
        JOIN LAB_MEMBER mentor ON mentee.MENTOR = mentor.MID
        ORDER BY mentor_name, mentee_name;
    """).fetchall()

    conn.close()
    return render_template(
        "mentorship.html",
        mentors=mentors,
        mentees=mentees,
        pairs=pairs,
        active_page="mentorship"
    )


# ========== 3. EQUIPMENT & USAGE ==========

@app.route("/equipment")
def equipment():
    conn = get_db()
    eq = conn.execute("SELECT * FROM EQUIPMENT ORDER BY EID;").fetchall()
    conn.close()
    return render_template("equipment.html", equipment=eq, active_page="equipment")


@app.route("/equipment/add", methods=["GET", "POST"])
@app.route("/equipment/edit/<int:eid>", methods=["GET", "POST"])
def add_or_edit_equipment(eid=None):
    conn = get_db()
    equipment = None
    if eid is not None:
        equipment = conn.execute("SELECT * FROM EQUIPMENT WHERE EID = ?;", (eid,)).fetchone()
        if not equipment:
            conn.close()
            flash("Equipment not found.", "error")
            return redirect(url_for("equipment"))

    if request.method == "POST":
        ename = request.form["ename"]
        etype = request.form.get("etype")
        status = request.form["status"]
        pdate = request.form.get("pdate") or None

        if equipment:
            conn.execute("""
                UPDATE EQUIPMENT
                SET ENAME = ?, ETYPE = ?, STATUS = ?, PDATE = ?
                WHERE EID = ?;
            """, (ename, etype, status, pdate, eid))
            flash("Equipment updated.", "success")
        else:
            conn.execute("""
                INSERT INTO EQUIPMENT (ENAME, ETYPE, STATUS, PDATE)
                VALUES (?, ?, ?, ?);
            """, (ename, etype, status, pdate))
            flash("Equipment added.", "success")

        conn.commit()
        conn.close()
        return redirect(url_for("equipment"))

    conn.close()
    return render_template("equipment.html", edit_equipment=equipment, active_page="equipment")


@app.route("/equipment/delete/<int:eid>", methods=["POST"])
def delete_equipment(eid):
    conn = get_db()
    conn.execute("DELETE FROM USES WHERE EID = ?;", (eid,))
    conn.execute("DELETE FROM EQUIPMENT WHERE EID = ?;", (eid,))
    conn.commit()
    conn.close()
    flash("Equipment deleted.", "success")
    return redirect(url_for("equipment"))


# ---- EQUIPMENT USAGE ----

@app.route("/equipment/usage")
def equipment_usage():
    conn = get_db()
    usage = conn.execute("""
        SELECT U.MID, M.NAME, U.EID, E.ENAME, U.SDATE, U.EDATE, U.PURPOSE
        FROM USES U
        JOIN LAB_MEMBER M ON U.MID = M.MID
        JOIN EQUIPMENT E ON U.EID = E.EID
        ORDER BY U.SDATE DESC;
    """).fetchall()
    conn.close()
    return render_template("equipment_usage.html", usage=usage, active_page="usage")


@app.route("/equipment/usage/add", methods=["GET", "POST"])
def add_usage():
    conn = get_db()

    if request.method == "POST":
        mid = int(request.form["mid"])
        eid = int(request.form["eid"])
        sdate = request.form["sdate"]
        edate = request.form.get("edate") or None
        purpose = request.form.get("purpose")

        # enforce "no more than 3 members simultaneously"
        if not edate:
            edate_for_check = "9999-12-31"
        else:
            edate_for_check = edate

        conflict_count = conn.execute("""
            SELECT COUNT(*) AS c
            FROM USES
            WHERE EID = ?
              AND SDATE <= ?
              AND (EDATE IS NULL OR EDATE >= ?);
        """, (eid, edate_for_check, sdate)).fetchone()["c"]

        if conflict_count >= 3:
            flash("Cannot add usage: equipment already used by 3 members in this time period.", "error")
        else:
            conn.execute("""
                INSERT INTO USES (MID, EID, SDATE, EDATE, PURPOSE)
                VALUES (?, ?, ?, ?, ?);
            """, (mid, eid, sdate, edate, purpose))
            conn.commit()
            flash("Usage record added.", "success")

    members = conn.execute("SELECT MID, NAME FROM LAB_MEMBER ORDER BY NAME;").fetchall()
    equipment = conn.execute("SELECT EID, ENAME FROM EQUIPMENT ORDER BY ENAME;").fetchall()
    conn.close()
    return render_template("equipment_usage.html",
                           add_members=members,
                           add_equipment=equipment,
                           active_page="usage")


# ---- CURRENT USERS OF A PIECE OF EQUIPMENT ----
@app.route("/equipment/current", methods=["GET", "POST"])
def current_equipment_users():
    results = []
    eid = None
    if request.method == "POST":
        eid = int(request.form["eid"])
        conn = get_db()
        results = conn.execute("""
            SELECT DISTINCT M.MID, M.NAME, P.PID, P.TITLE
            FROM USES U
            JOIN LAB_MEMBER M ON U.MID = M.MID
            LEFT JOIN WORKS W ON M.MID = W.MID
            LEFT JOIN PROJECT P ON W.PID = P.PID
            WHERE U.EID = ?
              AND U.SDATE <= date('now')
              AND (U.EDATE IS NULL OR U.EDATE >= date('now'));
        """, (eid,)).fetchall()
        conn.close()
    conn = get_db()
    equipment = conn.execute("SELECT EID, ENAME FROM EQUIPMENT ORDER BY ENAME;").fetchall()
    conn.close()
    return render_template(
        "equipment_usage.html",
        current_results=results,
        current_eid=eid,
        current_equipment_list=equipment,
        active_page="usage"
    )


# ========== 4. grantss & PUBLICATION REPORTING ==========

@app.route("/reports", methods=["GET", "POST"])
def reports():
    """
    4 reports:

      1) Top author(s) by total publications.
      2) Average number of student publications per major.
      3) Projects funded by a given grants and active in a given period.
      4) Top 3 most prolific members who worked on a project funded by a given grants.
    """
    conn = get_db()

    # 1) Top author(s) with highest number of publications
    top_authors = conn.execute("""
        SELECT LM.NAME,
               COUNT(P.PID) AS pub_count
        FROM PUBLISHES P
        JOIN LAB_MEMBER LM ON P.MID = LM.MID
        GROUP BY P.MID
        HAVING pub_count = (
            SELECT MAX(cnt) FROM (
                SELECT COUNT(*) AS cnt
                FROM PUBLISHES
                GROUP BY MID
            )
        );
    """).fetchall()

    # 2) Average number of student publications per major
    avg_by_major = conn.execute("""
        SELECT sub.MAJOR,
               AVG(sub.pub_count) AS avg_pubs
        FROM (
            SELECT S.MAJOR,
                   S.MID,
                   COUNT(P.PID) AS pub_count
            FROM STUDENT S
            LEFT JOIN PUBLISHES P ON S.MID = P.MID
            GROUP BY S.MID
        ) AS sub
        GROUP BY sub.MAJOR;
    """).fetchall()

    projects_in_period = None
    top3_for_grants = None   # <-- singular, matches template

    if request.method == "POST":
        report_type = request.form.get("report_type")

        # 3) Projects funded by a grants and active in a period
        if report_type == "projects_period":
            gid   = request.form.get("gid")   or None
            start = request.form.get("start") or "0000-01-01"
            end   = request.form.get("end")   or "9999-12-31"

            if gid:
                projects_in_period = conn.execute("""
                    SELECT DISTINCT PR.PID,
                           PR.TITLE,
                           PR.STATUS,
                           PR.SDATE,
                           PR.EDATE
                    FROM PROJECT PR
                    JOIN FUNDS F ON PR.PID = F.PID
                    WHERE F.GID = ?
                      AND PR.SDATE <= ?
                      AND (PR.EDATE IS NULL OR PR.EDATE >= ?);
                """, (gid, end, start)).fetchall()
            else:
                projects_in_period = []

        # 4) Top 3 prolific members for a given grants
        elif report_type == "top3_grants":   # <-- matches reports.html
            gid = request.form.get("gid") or None
            if gid:
                top3_for_grants = conn.execute("""
                    SELECT LM.NAME,
                           COUNT(P.PID) AS pub_count
                    FROM LAB_MEMBER LM
                    JOIN WORKS  W ON LM.MID = W.MID
                    JOIN FUNDS  F ON W.PID = F.PID
                    LEFT JOIN PUBLISHES P ON LM.MID = P.MID
                    WHERE F.GID = ?
                    GROUP BY LM.MID
                    ORDER BY pub_count DESC
                    LIMIT 3;
                """, (gid,)).fetchall()
            else:
                top3_for_grants = []

    conn.close()

    return render_template(
        "reports.html",
        top_authors=top_authors,
        avg_by_major=avg_by_major,
        projects_in_period=projects_in_period,
        top3_for_grants=top3_for_grants   # <-- singular
    )


# ---------- FLASH MESSAGE CATEGORY STYLING HELPER (OPTIONAL) ----------

@app.context_processor
def inject_today():
    return {"today": date.today().year}


if __name__ == "__main__":
    app.run(debug=True)
