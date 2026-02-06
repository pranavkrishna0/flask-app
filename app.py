from flask import Flask, render_template, request, redirect, url_for, abort, session, flash
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = "change-this-secret"  # replace with a secure random key in production

# 5 Art Groups
GROUPS = [
    {"id": 1, "name": "SAFDAR COMMUNE", "color": "#8b5cf6"},
    {"id": 2, "name": "GOURI COMMUNE", "color": "#ec4899"},
    {"id": 3, "name": "DABHOLKAR COMMUNE", "color": "#06b6d4"},
    {"id": 4, "name": "VEMULA COMMUNE", "color": "#f59e0b"},
    {"id": 5, "name": "KALBURGI COMMUNE", "color": "#22c55e"},
]

# Single admin credentials (change before deployment)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "adminpass"

# Initialize scoreboard dynamically from GROUPS
def initialize_scoreboard():
    return [
        {"group": g["name"], "points": 0, "events_completed": 0}
        for g in GROUPS
    ]

SCOREBOARD = initialize_scoreboard()


def update_scoreboard_ranks():
    """Recalculate rankings based on current points and events_completed"""
    # Sort by points (descending), then by events_completed (descending)
    sorted_groups = sorted(
        SCOREBOARD,
        key=lambda x: (-x["points"], -x["events_completed"])
    )
    
    # Assign ranks (handle ties)
    rank = 1
    for i, group in enumerate(sorted_groups):
        if i > 0:
            prev = sorted_groups[i - 1]
            if (group["points"] != prev["points"] or 
                group["events_completed"] != prev["events_completed"]):
                rank = i + 1
        group["rank"] = rank
    
    return sorted_groups

# Event types categorized
ON_STAGE_TYPES = [
    "Live Performance", "Music Concert", "Dance Showcase", 
    "Poetry Reading", "Theater Play"
]

OFF_STAGE_TYPES = [
    "Art Exhibition", "Interactive Workshop", "Film Screening",
    "Digital Art Display", "Sculpture Garden", "Photography Gallery", "Street Art"
]

ALL_EVENT_TYPES = ON_STAGE_TYPES + OFF_STAGE_TYPES

# Venues
VENUES = [
    "Main Stage", "Gallery A", "Gallery B", "Outdoor Plaza", "Studio Theater",
    "Workshop Room", "Digital Lab", "Garden Courtyard", "Rooftop Terrace", "Community Hall",
]

# Generate 40 events across multiple days
def generate_schedule():
    events = []
    base_date = datetime(2025, 2, 5)
    event_id = 1
    
    for day in range(5):  # 5 days of festival
        current_date = base_date + timedelta(days=day)
        date_str = current_date.strftime("%b %d, %Y")
        
        # 8 events per day (4 on stage, 4 off stage)
        times = ["10:00 AM", "11:30 AM", "1:00 PM", "2:30 PM", "4:00 PM", "5:30 PM", "7:00 PM", "8:30 PM"]
        
        for i, time in enumerate(times):
            group = GROUPS[event_id % 5]
            
            # Alternate between on stage and off stage
            is_on_stage = i % 2 == 0
            if is_on_stage:
                event_type = ON_STAGE_TYPES[event_id % len(ON_STAGE_TYPES)]
                category = "on_stage"
            else:
                event_type = OFF_STAGE_TYPES[event_id % len(OFF_STAGE_TYPES)]
                category = "off_stage"
            
            venue = VENUES[event_id % len(VENUES)]
            status = "Upcoming" if day > 0 or i > 2 else ("Live" if i == 2 else "Completed")
            
            # For completed events: create a podium (top 3) with teams and points
            results = None
            if status == "Completed":
                # Build a deterministic podium rotated by event id so results vary
                # Points: 1st=10, 2nd=8, 3rd=6, 4th=4, 5th=2
                point_values = [10, 8, 6, 4, 2]
                results = []
                for pos_offset in range(3):
                    idx = (event_id + pos_offset) % len(GROUPS)
                    podium_group = GROUPS[idx]
                    position = pos_offset + 1
                    points = point_values[pos_offset]
                    results.append({
                        "position": position,
                        "group": podium_group["name"],
                        "group_id": podium_group["id"],
                        "points": points,
                    })
            
            events.append({
                "id": event_id,
                "date": date_str,
                "time": time,
                "group": group["name"],
                "group_id": group["id"],
                "event_type": event_type,
                "category": category,
                "venue": venue,
                "status": status,
                "results": results,
                "results_applied": False,
            })
            event_id += 1
    
    return events

SCHEDULE = generate_schedule()


@app.route("/")
def index():
    ranked_scoreboard = update_scoreboard_ranks()
    return render_template("index.html", scoreboard=ranked_scoreboard, schedule=SCHEDULE[:6], groups=GROUPS)


@app.route("/scoreboard")
def scoreboard():
    ranked_scoreboard = update_scoreboard_ranks()
    return render_template("scoreboard.html", scoreboard=ranked_scoreboard, groups=GROUPS)


@app.route("/schedule")
@app.route("/schedule/<category>")
def schedule(category=None):
    # Separate events into on_stage and off_stage
    on_stage_events = [e for e in SCHEDULE if e["category"] == "on_stage"]
    off_stage_events = [e for e in SCHEDULE if e["category"] == "off_stage"]
    
    # Filter based on category if specified
    if category == "on_stage":
        on_stage_events = on_stage_events
        off_stage_events = []
    elif category == "off_stage":
        on_stage_events = []
        off_stage_events = off_stage_events
    
    # Admin detection via session
    is_admin = session.get("is_admin") is True

    return render_template("schedule.html", 
                          on_stage_events=on_stage_events, 
                          off_stage_events=off_stage_events, 
                          current_category=category,
                          groups=GROUPS,
                          is_admin=is_admin)


def find_scoreboard_entry(group_name):
    for entry in SCOREBOARD:
        if entry["group"] == group_name:
            return entry
    return None


def apply_event_results(event, apply=True):
    # apply=True adds points; apply=False subtracts points
    if not event.get("results"):
        return
    if apply and event.get("results_applied"):
        return
    if not apply and not event.get("results_applied"):
        return

    for r in event["results"]:
        sb = find_scoreboard_entry(r["group"])
        if not sb:
            continue
        if apply:
            sb["points"] += r["points"]
            sb["events_completed"] = sb.get("events_completed", 0) + 1
        else:
            sb["points"] = max(0, sb["points"] - r["points"])
            sb["events_completed"] = max(0, sb.get("events_completed", 1) - 1)

    event["results_applied"] = apply


@app.route('/event/<int:event_id>/toggle', methods=["POST"])
def toggle_event(event_id):
    # Admin protection: require logged-in admin
    if not session.get("is_admin"):
        abort(403)

    event = next((e for e in SCHEDULE if e["id"] == event_id), None)
    if not event:
        abort(404)

    # Toggle status
    if event.get("status") == "Completed":
        # unapply results (if applied) and mark upcoming
        apply_event_results(event, apply=False)
        event["status"] = "Upcoming"
        event["results"] = None
        event["results_applied"] = False
    else:
        # mark completed and create results if missing
        event["status"] = "Completed"
        if not event.get("results"):
            point_values = [10, 8, 6, 4, 2]
            results = []
            for pos_offset in range(3):
                idx = (event_id + pos_offset) % len(GROUPS)
                podium_group = GROUPS[idx]
                points = point_values[pos_offset]
                results.append({
                    "position": pos_offset + 1,
                    "group": podium_group["name"],
                    "group_id": podium_group["id"],
                    "points": points,
                })
            event["results"] = results
        apply_event_results(event, apply=True)

    return redirect(request.referrer or url_for("schedule"))


@app.route('/event/<int:event_id>/set_results', methods=["POST"])
def set_results(event_id):
    # Admin-only
    if not session.get("is_admin"):
        abort(403)

    event = next((e for e in SCHEDULE if e["id"] == event_id), None)
    if not event:
        abort(404)

    # Collect positions from the form; each position can have multiple teams (ties)
    # Form sends pos1, pos2, ... with checkboxes allowing multiple selections per position
    # Points: 1st=10, 2nd=8, 3rd=6, 4th=4, 5th=2
    point_values = [10, 8, 6, 4, 2]
    selected = []
    for i in range(1, 6):
        teams = request.form.getlist(f"pos{i}")
        print(f"DEBUG pos{i}: {teams}")  # Debug output
        if teams:
            points = point_values[i - 1]  # i starts at 1, array starts at 0
            for team_name in teams:
                if team_name:  # skip empty strings
                    gid = next((g["id"] for g in GROUPS if g["name"] == team_name), None)
                    selected.append({
                        "position": i,
                        "group": team_name,
                        "group_id": gid,
                        "points": points,
                    })

    print(f"DEBUG selected results: {selected}")  # Debug output

    if not selected:
        flash("No rankings submitted.", "error")
        return redirect(request.referrer or url_for("schedule"))

    # If previous results applied, unapply them first
    if event.get("results_applied"):
        print(f"DEBUG: Unapplying previous results")  # Debug output
        apply_event_results(event, apply=False)

    event["results"] = selected
    event["status"] = "Completed"
    
    print(f"DEBUG: Applying new results. SCOREBOARD before: {SCOREBOARD}")  # Debug output
    apply_event_results(event, apply=True)
    print(f"DEBUG: SCOREBOARD after: {SCOREBOARD}")  # Debug output

    flash("Results saved and applied.", "success")
    return redirect(request.referrer or url_for("schedule"))


@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["is_admin"] = True
            flash("Logged in as admin.", "success")
            return redirect(url_for("schedule"))
        else:
            flash("Invalid credentials.", "error")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route('/logout')
def logout():
    session.pop("is_admin", None)
    flash("Logged out.", "info")
    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)