"""
Event Management & Ticketing System - Website (Flask + MySQL + MongoDB)
Install once:  pip install flask mysql-connector-python pymongo
Run:           python web_app.py      then open  http://127.0.0.1:5000
"""
import os
import secrets
import segno
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from jinja2 import ChoiceLoader, FileSystemLoader, DictLoader
from markupsafe import Markup
import mysql.connector
from pymongo import MongoClient

# ============ CHANGE ONLY THIS (keep the quotes!) ============
MYSQL_PASSWORD = "202401070192@07"
# =============================================================
CFG = {
    "host": os.environ.get("MYSQL_HOST", "localhost"),
    "port": int(os.environ.get("MYSQL_PORT", "3306")),
    "user": os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", MYSQL_PASSWORD),
    "database": os.environ.get("MYSQL_DATABASE", "event_ticketing"),
}
mongo = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))[os.environ.get("MONGO_DB", "event_ticketing_nosql")]

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "event-ticketing-secret")


# ---------- helpers ----------

# ---------- SVG Icon Helpers (No Emojis) ----------
SVG_ICONS = {'ticket': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2"/><path d="M13 17v2"/><path d="M13 11v2"/></svg>', 'calendar': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>', 'dashboard': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/></svg>', 'checkin': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><polyline points="9 12 11 14 15 10"/></svg>', 'users': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>', 'user': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><circle cx="12" cy="8" r="5"/><path d="M20 21a8 8 0 0 0-16 0"/></svg>', 'clock': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>', 'map-pin': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>', 'star': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="#f59e0b" stroke="#f59e0b" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>', 'star-empty': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="#cbd5e1" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>', 'bell': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></svg>', 'plus': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="16"/><line x1="8" x2="16" y1="12" y2="12"/></svg>', 'search': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><circle cx="11" cy="11" r="8"/><line x1="21" x2="16.65" y1="21" y2="16.65"/></svg>', 'login': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><polyline points="10 17 15 12 10 7"/><line x1="15" x2="3" y1="12" y2="12"/></svg>', 'logout': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" x2="9" y1="12" y2="12"/></svg>', 'user-plus': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><line x1="19" x2="19" y1="8" y2="14"/><line x1="22" x2="16" y1="11" y2="11"/></svg>', 'shield': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>', 'check-circle': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>', 'x-circle': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><circle cx="12" cy="12" r="10"/><line x1="15" x2="9" y1="9" y2="15"/><line x1="9" x2="15" y1="9" y2="15"/></svg>', 'building': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><rect width="16" height="20" x="4" y="2" rx="2" ry="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/><path d="M12 6h.01"/><path d="M12 10h.01"/><path d="M12 14h.01"/><path d="M16 10h.01"/><path d="M16 14h.01"/><path d="M8 10h.01"/><path d="M8 14h.01"/></svg>', 'rupee': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><line x1="6" x2="18" y1="4" y2="4"/><line x1="6" x2="18" y1="8" y2="8"/><path d="M6 13h4a4 4 0 0 0 0-8"/><path d="m6 13 8 9"/></svg>', 'activity': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>', 'credit-card': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><rect width="20" height="14" x="2" y="5" rx="2"/><line x1="2" x2="22" y1="10" y2="10"/></svg>', 'printer': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect width="12" height="8" x="6" y="14"/></svg>', 'sparkles': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>', 'tag': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M12 2H2v10l9.29 9.29c.94.94 2.48.94 3.42 0l6.58-6.58c.94-.94.94-2.48 0-3.42L12 2Z"/><circle cx="7" cy="7" r=".5" fill="currentColor"/></svg>', 'receipt': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1-2-1Z"/><path d="M16 8h-8"/><path d="M16 12h-8"/><path d="M11 16h-3"/></svg>', 'arrow-left': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><line x1="19" x2="5" y1="12" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>', 'eye': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>', 'compass': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>', 'tech': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><rect width="18" height="12" x="3" y="4" rx="2"/><line x1="2" x2="22" y1="20" y2="20"/></svg>', 'music': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>', 'business': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><rect width="20" height="14" x="2" y="7" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>', 'festival': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>', 'comedy': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/><line x1="9" x2="9.01" y1="9" y2="9"/><line x1="15" x2="15.01" y1="9" y2="9"/></svg>', 'sports': '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="svg-icon {c}"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6"/><path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22"/><path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg>'}
CAT_MAP = {'Technology': 'tech', 'Music': 'music', 'Business': 'business', 'Festival': 'festival', 'Comedy': 'comedy', 'Sports': 'sports'}

def render_icon(name, size=18, cls=""):
    tmpl = SVG_ICONS.get(name) or SVG_ICONS.get("ticket")
    return Markup(tmpl.format(s=size, c=cls))

def render_cat_icon(cat, size=20, cls=""):
    icon_name = CAT_MAP.get(cat, "calendar")
    return render_icon(icon_name, size, cls)

def render_stars(rating, max_stars=5):
    try:
        r = float(rating or 0)
    except (ValueError, TypeError):
        r = 0
    full = int(round(r))
    empty = max(0, max_stars - full)
    html = render_icon("star", 15) * full + render_icon("star-empty", 15) * empty
    return Markup(f'<span class="stars-wrap" title="{r}/5">{html}</span>')


# ---------- Database Adapter (Real MySQL/Mongo with Serverless Fallback) ----------
def check_mysql_health():
    try:
        c = mysql.connector.connect(**CFG, connection_timeout=2)
        c.close()
        return True
    except Exception:
        return False

MYSQL_AVAILABLE = check_mysql_health()

if not MYSQL_AVAILABLE:
    try:
        from serverless_db import serverless_sql_all, serverless_sql_exec, MockMongo
        sql_all = serverless_sql_all
        sql_exec = serverless_sql_exec
        mongo = MockMongo()
    except ImportError:
        from event_ticketing.serverless_db import serverless_sql_all, serverless_sql_exec, MockMongo
        sql_all = serverless_sql_all
        sql_exec = serverless_sql_exec
        mongo = MockMongo()
else:
    def sql_all(q, p=()):
        c = mysql.connector.connect(**CFG)
        cur = c.cursor(dictionary=True)
        cur.execute(q, p)
        rows = cur.fetchall()
        cur.close(); c.close()
        return rows

    def sql_exec(q, p=()):
        c = mysql.connector.connect(**CFG)
        cur = c.cursor()
        cur.execute(q, p)
        c.commit()
        cur.close(); c.close()


def current_role():
    uid = session.get("uid")
    rows = sql_all("SELECT role FROM users WHERE user_id = %s", (uid,)) if uid else []
    return rows[0]["role"] if rows else None


def qr(data):
    return segno.make(data, error="m").svg_data_uri(scale=6, border=1)


def booking_row(bid):
    rows = sql_all("""SELECT b.*, u.name, u.email, e.event_id, e.title, e.event_date, e.organizer_id, v.venue_name, v.city,
        t.type_name, p.method, p.payment_status, k.ticket_code, k.checked_in, k.checked_in_at
        FROM bookings b JOIN users u ON b.user_id = u.user_id JOIN ticket_types t ON b.ticket_type_id = t.ticket_type_id
        JOIN events e ON t.event_id = e.event_id JOIN venues v ON e.venue_id = v.venue_id
        LEFT JOIN payments p ON p.booking_id = b.booking_id LEFT JOIN tickets k ON k.booking_id = b.booking_id
        WHERE b.booking_id = %s""", (bid,))
    return rows[0] if rows else None


def avg_ratings():
    res = mongo.reviews.aggregate([{"$group": {"_id": "$event_id", "avg": {"$avg": "$rating"}, "n": {"$sum": 1}}}])
    return {r["_id"]: (round(r["avg"], 1), r["n"]) for r in res}


def log(uid, action, **extra):
    d = {"user_id": uid, "action": action, "timestamp": datetime.utcnow()}
    d.update(extra)
    mongo.activity_logs.insert_one(d)


@app.context_processor
def inject():
    me = None
    if session.get("uid"):
        rows = sql_all("SELECT user_id, name, role FROM users WHERE user_id = %s", (session["uid"],))
        me = rows[0] if rows else None
    return {
        "me": me,
        "icon": render_icon,
        "cat_icon": render_cat_icon,
        "stars": render_stars,
    }


# ---------- pages ----------
@app.route("/")
def index():
    cat, q = request.args.get("cat"), request.args.get("q", "").strip()
    qs = """SELECT e.*, v.venue_name, v.city,
            (SELECT MIN(price) FROM ticket_types t WHERE t.event_id = e.event_id) AS min_price,
            (SELECT COALESCE(SUM(available_qty),0) FROM ticket_types t WHERE t.event_id = e.event_id) AS seats_left
            FROM events e JOIN venues v ON e.venue_id = v.venue_id WHERE 1=1"""
    p = []
    if cat:
        qs += " AND e.category = %s"; p.append(cat)
    if q:
        qs += " AND (e.title LIKE %s OR v.city LIKE %s)"; p += [f"%{q}%", f"%{q}%"]
    events = sql_all(qs + " ORDER BY e.event_date", tuple(p))
    upcoming = [e for e in events if e["status"] in ("upcoming", "ongoing")]
    past = [e for e in reversed(events) if e["status"] not in ("upcoming", "ongoing")]
    cats = [r["category"] for r in sql_all("SELECT DISTINCT category FROM events")]
    tags = {d["event_id"]: d.get("tags", []) for d in mongo.event_details.find({}, {"event_id": 1, "tags": 1})}
    stats = sql_all("""SELECT (SELECT COUNT(*) FROM events WHERE status IN ('upcoming','ongoing')) AS live,
        (SELECT COUNT(*) FROM venues) AS venues, (SELECT COUNT(DISTINCT city) FROM venues) AS cities,
        (SELECT COALESCE(SUM(b.quantity),0) FROM bookings b JOIN payments p ON p.booking_id = b.booking_id
         WHERE b.status='confirmed' AND p.payment_status='success') AS sold""")[0]
    return render_template("index.html", upcoming=upcoming, past=past, cats=cats, cat=cat, q=q,
                           ratings=avg_ratings(), tags=tags, stats=stats)


@app.route("/event/<int:eid>")
def event(eid):
    rows = sql_all("""SELECT e.*, v.venue_name, v.city, v.capacity, u.name AS organizer FROM events e
                      JOIN venues v ON e.venue_id = v.venue_id JOIN users u ON e.organizer_id = u.user_id
                      WHERE e.event_id = %s""", (eid,))
    if not rows:
        return "Event not found", 404
    tickets = sql_all("SELECT * FROM ticket_types WHERE event_id = %s", (eid,))
    detail = mongo.event_details.find_one({"event_id": eid}) or {}
    reviews = list(mongo.reviews.find({"event_id": eid}).sort("date", -1))
    names = {u["user_id"]: u["name"] for u in sql_all("SELECT user_id, name FROM users")}
    return render_template("event.html", e=rows[0], tickets=tickets, d=detail, reviews=reviews,
                           names=names, rating=avg_ratings().get(eid))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        rows = sql_all("SELECT user_id, name FROM users WHERE email = %s", (request.form["email"].strip().lower(),))
        if rows:
            session["uid"] = rows[0]["user_id"]
            flash(f"Welcome back, {rows[0]['name']}!", "ok")
            return redirect(url_for("index"))
        flash("No account with that email. Please register first.", "error")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        phone = request.form.get("phone", "").strip()
        if not name or not email:
            flash("Name and email are required.", "error")
        elif sql_all("SELECT 1 FROM users WHERE email = %s", (email,)):
            flash("This email is already registered. Please login.", "error")
        else:
            if MYSQL_AVAILABLE:
                c = mysql.connector.connect(**CFG)
                cur = c.cursor()
                cur.execute("INSERT INTO users (name, email, phone, role) VALUES (%s, %s, %s, 'customer')", (name, email, phone))
                c.commit()
                uid = cur.lastrowid
                cur.close(); c.close()
            else:
                sql_exec("INSERT INTO users (name, email, phone, role) VALUES (%s, %s, %s, 'customer')", (name, email, phone))
                last_u = sql_all("SELECT user_id FROM users ORDER BY user_id DESC LIMIT 1")
                uid = last_u[0]["user_id"]
            session["uid"] = uid
            log(uid, "REGISTERED")
            flash(f"Account created. Welcome, {name}!", "ok")
            return redirect(url_for("index"))
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("uid", None)
    flash("You have been logged out.", "ok")
    return redirect(url_for("index"))


@app.route("/book", methods=["POST"])
def book():
    eid = int(request.form["event_id"])
    uid = session.get("uid")
    if not uid:
        flash("Please login or register (top right) before booking.", "error")
        return redirect(url_for("event", eid=eid))
    if current_role() != "customer":
        flash("Booking is for customers only. Admins and organizers manage events instead.", "error")
        return redirect(url_for("event", eid=eid))
    st = sql_all("SELECT status FROM events WHERE event_id = %s", (eid,))
    if not st or st[0]["status"] not in ("upcoming", "ongoing"):
        flash("Booking is closed for this event.", "error")
        return redirect(url_for("event", eid=eid))
    tid, qty, method = int(request.form["ticket_type_id"]), int(request.form["qty"]), request.form["method"]
    nxt = url_for("event", eid=eid)
    if MYSQL_AVAILABLE:
        c = mysql.connector.connect(**CFG)
        cur = c.cursor()
        try:
            cur.callproc("book_ticket", (uid, tid, qty, method))   # stored procedure + transaction
            bid = None
            for r in cur.stored_results():
                row = r.fetchone()
                bid = row[0] if row else bid
            c.commit()
            sql_exec("UPDATE payments SET payment_status='pending' WHERE booking_id = %s", (bid,))
            flash("Seats reserved! Complete the payment to get your ticket.", "ok")
            nxt = url_for("pay", bid=bid)
            log(uid, "BOOKING_CREATED", booking_id=bid, event_id=eid)
            mongo.notifications.insert_one({"user_id": uid, "message": f"Your booking #{bid} is confirmed",
                                            "type": "booking", "read": False, "created_at": datetime.utcnow()})
        except mysql.connector.Error as e:
            c.rollback()
            flash(f"Booking failed: {e.msg}", "error")
            log(uid, "BOOKING_FAILED", ticket_type_id=tid, reason=e.msg)
        finally:
            cur.close(); c.close()
    else:
        try:
            t = sql_all("SELECT available_qty, price FROM ticket_types WHERE ticket_type_id = %s", (tid,))
            if not t or t[0]["available_qty"] < qty:
                flash("Booking failed: Not enough seats available.", "error")
            else:
                total = t[0]["price"] * qty
                sql_exec("UPDATE ticket_types SET available_qty = available_qty - %s WHERE ticket_type_id = %s", (qty, tid))
                sql_exec("INSERT INTO bookings (user_id, ticket_type_id, quantity, total_amount, status) VALUES (%s, %s, %s, %s, 'confirmed')", (uid, tid, qty, total))
                last_b = sql_all("SELECT booking_id FROM bookings ORDER BY booking_id DESC LIMIT 1")
                bid = last_b[0]["booking_id"] if last_b else 1
                sql_exec("INSERT INTO payments (booking_id, amount, method, payment_status) VALUES (%s, %s, %s, 'pending')", (bid, total, method))
                flash("Seats reserved! Complete the payment to get your ticket.", "ok")
                nxt = url_for("pay", bid=bid)
                log(uid, "BOOKING_CREATED", booking_id=bid, event_id=eid)
                mongo.notifications.insert_one({"user_id": uid, "message": f"Your booking #{bid} is confirmed",
                                                "type": "booking", "read": False, "created_at": datetime.utcnow()})
        except Exception as e:
            flash(f"Booking failed: {e}", "error")
    return redirect(nxt)


@app.route("/review", methods=["POST"])
def review():
    eid, uid = int(request.form["event_id"]), session.get("uid")
    if uid and current_role() != "customer":
        flash("Only customers can review events.", "error")
    elif not uid:
        flash("Please login or register (top right) before reviewing.", "error")
    else:
        mongo.reviews.insert_one({"event_id": eid, "user_id": uid, "rating": int(request.form["rating"]),
                                  "comment": request.form["comment"], "date": datetime.utcnow()})
        log(uid, "REVIEW_ADDED", event_id=eid)
        flash("Thanks! Your review was saved in MongoDB.", "ok")
    return redirect(url_for("event", eid=eid))


@app.route("/pay/<int:bid>", methods=["GET", "POST"])
def pay(bid):
    b = booking_row(bid)
    if not b or b["user_id"] != session.get("uid"):
        flash("Booking not found.", "error")
        return redirect(url_for("index"))
    if b["payment_status"] == "success":
        return redirect(url_for("ticket", bid=bid))
    if b["status"] != "confirmed":
        flash("This booking was cancelled.", "error")
        return redirect(url_for("bookings"))
    if request.method == "POST":
        sql_exec("UPDATE payments SET payment_status='success', paid_at=NOW() WHERE booking_id = %s", (bid,))
        sql_exec("INSERT IGNORE INTO tickets (booking_id, ticket_code) VALUES (%s, %s)",
                 (bid, "EVT-%05d-%s" % (bid, secrets.token_hex(2).upper())))
        log(b["user_id"], "PAYMENT_SUCCESS", booking_id=bid, amount=float(b["total_amount"]))
        mongo.notifications.insert_one({"user_id": b["user_id"], "message": f"Payment received for booking #{bid}. Your e-ticket is ready.",
                                        "type": "payment", "read": False, "created_at": datetime.utcnow()})
        flash("Payment successful! Here is your e-ticket.", "ok")
        return redirect(url_for("ticket", bid=bid))
    upi = f"upi://pay?pa=eventhub@upi&pn=EventHub&am={b['total_amount']}&cu=INR&tn=Booking{bid}"
    return render_template("pay.html", b=b, qr=qr(upi))


@app.route("/ticket/<int:bid>")
def ticket(bid):
    b, uid, role = booking_row(bid), session.get("uid"), current_role()
    if not b or not (b["user_id"] == uid or role == "admin" or (role == "organizer" and b["organizer_id"] == uid)):
        flash("Ticket not found.", "error")
        return redirect(url_for("index"))
    if b["payment_status"] != "success" or not b["ticket_code"]:
        flash("Complete the payment to get your ticket.", "error")
        return redirect(url_for("pay", bid=bid) if b["user_id"] == uid else url_for("index"))
    return render_template("ticket.html", b=b, qr=qr(b["ticket_code"]))


@app.route("/checkin", methods=["GET", "POST"])
def checkin():
    role = current_role()
    if role not in ("admin", "organizer"):
        flash("Check-in is only for organizers and admins.", "error")
        return redirect(url_for("login"))
    oid = None if role == "admin" else session["uid"]
    result = None
    if request.method == "POST":
        code = request.form["code"].strip().upper()
        rows = sql_all("SELECT booking_id FROM tickets WHERE ticket_code = %s", (code,))
        b = booking_row(rows[0]["booking_id"]) if rows else None
        if not b:
            result = ("error", "Invalid ticket code.", None)
        elif oid and b["organizer_id"] != oid:
            result = ("error", "This ticket is for another organizer's event.", None)
        elif b["status"] != "confirmed" or b["payment_status"] != "success":
            result = ("error", "Ticket is not valid (cancelled or unpaid).", b)
        elif b["checked_in"]:
            result = ("error", f"Already used at {b['checked_in_at']:%d %b, %I:%M %p}.", b)
        else:
            sql_exec("UPDATE tickets SET checked_in=1, checked_in_at=NOW() WHERE ticket_code = %s", (code,))
            log(session["uid"], "CHECK_IN", booking_id=b["booking_id"], event_id=b["event_id"])
            result = ("ok", "Check-in successful. Welcome in!", b)
    recent = sql_all("""SELECT k.ticket_code, u.name, e.title, k.checked_in_at FROM tickets k
        JOIN bookings b ON k.booking_id = b.booking_id JOIN users u ON b.user_id = u.user_id
        JOIN ticket_types t ON b.ticket_type_id = t.ticket_type_id JOIN events e ON t.event_id = e.event_id
        WHERE k.checked_in = 1 AND (%s IS NULL OR e.organizer_id = %s) ORDER BY k.checked_in_at DESC LIMIT 8""", (oid, oid))
    return render_template("checkin.html", result=result, recent=recent)


def staff_only():
    role = current_role()
    if role not in ("admin", "organizer"):
        flash("This area is only for organizers and admins.", "error")
        return None
    return role


@app.route("/manage")
def manage():
    role = staff_only()
    if not role:
        return redirect(url_for("login"))
    oid = None if role == "admin" else session["uid"]
    events = sql_all("""SELECT e.event_id, e.title, e.category, e.event_date, e.status, v.venue_name, u.name AS organizer,
        COALESCE(SUM(t.total_qty),0) AS total, COALESCE(SUM(t.available_qty),0) AS avail
        FROM events e JOIN venues v ON e.venue_id = v.venue_id JOIN users u ON e.organizer_id = u.user_id
        LEFT JOIN ticket_types t ON t.event_id = e.event_id WHERE (%s IS NULL OR e.organizer_id = %s)
        GROUP BY e.event_id, e.title, e.category, e.event_date, e.status, v.venue_name, u.name
        ORDER BY e.event_date DESC""", (oid, oid))
    venues = sql_all("SELECT venue_id, venue_name, city FROM venues")
    return render_template("manage.html", role=role, events=events, venues=venues)


@app.route("/manage/create", methods=["POST"])
def create_event():
    if not staff_only():
        return redirect(url_for("login"))
    f = request.form
    if MYSQL_AVAILABLE:
        c = mysql.connector.connect(**CFG)
        cur = c.cursor()
        try:
            cur.execute("INSERT INTO events (title, category, event_date, venue_id, organizer_id, status) VALUES (%s,%s,%s,%s,%s,'upcoming')",
                        (f["title"], f["category"], f["event_date"].replace("T", " "), int(f["venue_id"]), session["uid"]))
            eid = cur.lastrowid
            for i in (1, 2):
                if f.get(f"tname{i}", "").strip():
                    qty = int(f[f"tqty{i}"])
                    cur.execute("INSERT INTO ticket_types (event_id, type_name, price, total_qty, available_qty) VALUES (%s,%s,%s,%s,%s)",
                                (eid, f[f"tname{i}"].strip(), float(f[f"tprice{i}"]), qty, qty))
            c.commit()
        except (mysql.connector.Error, ValueError, KeyError) as e:
            c.rollback()
            flash(f"Could not create event: {e}", "error")
            return redirect(url_for("manage"))
        finally:
            cur.close(); c.close()
    else:
        try:
            sql_exec("INSERT INTO events (title, category, event_date, venue_id, organizer_id, status) VALUES (%s,%s,%s,%s,%s,'upcoming')",
                     (f["title"], f["category"], f["event_date"].replace("T", " "), int(f["venue_id"]), session["uid"]))
            last_e = sql_all("SELECT event_id FROM events ORDER BY event_id DESC LIMIT 1")
            eid = last_e[0]["event_id"] if last_e else 1
            for i in (1, 2):
                if f.get(f"tname{i}", "").strip():
                    qty = int(f[f"tqty{i}"])
                    sql_exec("INSERT INTO ticket_types (event_id, type_name, price, total_qty, available_qty) VALUES (%s,%s,%s,%s,%s)",
                             (eid, f[f"tname{i}"].strip(), float(f[f"tprice{i}"]), qty, qty))
        except Exception as e:
            flash(f"Could not create event: {e}", "error")
            return redirect(url_for("manage"))
    mongo.event_details.insert_one({"event_id": eid, "description": f["description"],
        "tags": [t.strip() for t in f["tags"].split(",") if t.strip()], "speakers": [], "schedule": [], "images": []})
    log(session["uid"], "EVENT_CREATED", event_id=eid)
    flash(f"Event created (ID #{eid}). It is now live for customers.", "ok")
    return redirect(url_for("manage"))


@app.route("/event/<int:eid>/attendees")
def attendees(eid):
    role = staff_only()
    if not role:
        return redirect(url_for("login"))
    ev = sql_all("SELECT title, organizer_id FROM events WHERE event_id = %s", (eid,))
    if not ev or (role == "organizer" and ev[0]["organizer_id"] != session["uid"]):
        flash("Event not found or not yours.", "error")
        return redirect(url_for("manage"))
    rows = sql_all("""SELECT b.booking_id, u.name, u.email, t.type_name, b.quantity, b.total_amount, b.status,
        p.payment_status, k.ticket_code, k.checked_in FROM bookings b JOIN users u ON b.user_id = u.user_id
        JOIN ticket_types t ON b.ticket_type_id = t.ticket_type_id LEFT JOIN payments p ON p.booking_id = b.booking_id
        LEFT JOIN tickets k ON k.booking_id = b.booking_id WHERE t.event_id = %s ORDER BY b.booking_id DESC""", (eid,))
    return render_template("attendees.html", ev=ev[0], rows=rows)


@app.route("/admin/users")
def users_page():
    if current_role() != "admin":
        flash("Only admins can manage users and venues.", "error")
        return redirect(url_for("index"))
    people = sql_all("""SELECT u.user_id, u.name, u.email, u.phone, u.role, COUNT(b.booking_id) AS bookings
        FROM users u LEFT JOIN bookings b ON b.user_id = u.user_id GROUP BY u.user_id, u.name, u.email, u.phone, u.role""")
    return render_template("users.html", people=people, venues=sql_all("SELECT * FROM venues"))


@app.route("/admin/role/<int:uid>", methods=["POST"])
def set_role(uid):
    if current_role() != "admin":
        return redirect(url_for("index"))
    if uid == session["uid"]:
        flash("You cannot change your own role.", "error")
    elif request.form["role"] in ("customer", "organizer", "admin"):
        sql_exec("UPDATE users SET role = %s WHERE user_id = %s", (request.form["role"], uid))
        log(session["uid"], "ROLE_CHANGED", target_user=uid, role=request.form["role"])
        flash("Role updated.", "ok")
    return redirect(url_for("users_page"))


@app.route("/admin/venue", methods=["POST"])
def add_venue():
    if current_role() != "admin":
        return redirect(url_for("index"))
    try:
        sql_exec("INSERT INTO venues (venue_name, city, capacity) VALUES (%s,%s,%s)",
                 (request.form["name"], request.form["city"], int(request.form["capacity"])))
        flash("Venue added.", "ok")
    except (mysql.connector.Error, ValueError) as e:
        flash(f"Could not add venue: {e}", "error")
    return redirect(url_for("users_page"))


@app.route("/bookings")
def bookings():
    uid = session.get("uid")
    rows = []
    if uid:
        rows = sql_all("""SELECT b.booking_id, e.event_id, e.title, e.event_date, t.type_name, b.quantity,
                          b.total_amount, b.status, p.method, p.payment_status
                          FROM bookings b JOIN ticket_types t ON b.ticket_type_id = t.ticket_type_id
                          JOIN events e ON t.event_id = e.event_id
                          LEFT JOIN payments p ON p.booking_id = b.booking_id
                          WHERE b.user_id = %s ORDER BY b.booking_id DESC""", (uid,))
    notes = list(mongo.notifications.find({"user_id": uid}).sort("created_at", -1).limit(5)) if uid else []
    return render_template("bookings.html", rows=rows, notes=notes)


@app.route("/cancel/<int:bid>", methods=["POST"])
def cancel(bid):
    uid = session.get("uid")
    if MYSQL_AVAILABLE:
        c = mysql.connector.connect(**CFG)
        cur = c.cursor()
        cur.execute("UPDATE bookings SET status='cancelled' WHERE booking_id=%s AND user_id=%s AND status='confirmed'", (bid, uid))
        if cur.rowcount:
            cur.execute("UPDATE payments SET payment_status = CASE WHEN payment_status='pending' THEN 'failed' ELSE 'refunded' END WHERE booking_id=%s", (bid,))
            c.commit()
            log(uid, "BOOKING_CANCELLED", booking_id=bid)
            mongo.notifications.insert_one({"user_id": uid, "message": f"Refund for booking #{bid} processed",
                                            "type": "refund", "read": False, "created_at": datetime.utcnow()})
            flash("Booking cancelled. Tickets returned to stock (trigger) and payment refunded.", "ok")
        cur.close(); c.close()
    else:
        b_info = sql_all("SELECT ticket_type_id, quantity FROM bookings WHERE booking_id=%s AND user_id=%s AND status='confirmed'", (bid, uid))
        if b_info:
            sql_exec("UPDATE bookings SET status='cancelled' WHERE booking_id=%s", (bid,))
            sql_exec("UPDATE payments SET payment_status='refunded' WHERE booking_id=%s", (bid,))
            sql_exec("UPDATE ticket_types SET available_qty = available_qty + %s WHERE ticket_type_id = %s", (b_info[0]["quantity"], b_info[0]["ticket_type_id"]))
            log(uid, "BOOKING_CANCELLED", booking_id=bid)
            mongo.notifications.insert_one({"user_id": uid, "message": f"Refund for booking #{bid} processed",
                                            "type": "refund", "read": False, "created_at": datetime.utcnow()})
            flash("Booking cancelled. Tickets returned to stock and payment refunded.", "ok")
    return redirect(url_for("bookings"))


@app.route("/admin")
def admin():
    role = current_role()
    if role not in ("admin", "organizer"):
        flash("The dashboard is only for organizers and admins. Login with an admin or organizer email.", "error")
        return redirect(url_for("login"))
    oid = None if role == "admin" else session["uid"]
    sc = (oid, oid)
    W = "(%s IS NULL OR e.organizer_id = %s)"
    kpi = sql_all(f"""SELECT COALESCE(SUM(CASE WHEN b.status='confirmed' AND p.payment_status='success' THEN b.total_amount END),0) revenue,
        COALESCE(SUM(CASE WHEN b.status='confirmed' AND p.payment_status='success' THEN b.quantity END),0) tickets,
        COUNT(b.booking_id) bookings, COUNT(DISTINCT b.user_id) customers
        FROM bookings b JOIN ticket_types t ON b.ticket_type_id = t.ticket_type_id
        JOIN events e ON t.event_id = e.event_id LEFT JOIN payments p ON p.booking_id = b.booking_id WHERE {W}""", sc)[0]
    sales = sql_all(f"""SELECT e.event_id, e.title, e.status,
        COALESCE(SUM(CASE WHEN b.status='confirmed' AND p.payment_status='success' THEN b.quantity END),0) sold,
        COALESCE(SUM(CASE WHEN b.status='confirmed' AND p.payment_status='success' THEN b.total_amount END),0) revenue
        FROM events e LEFT JOIN ticket_types t ON t.event_id = e.event_id
        LEFT JOIN bookings b ON b.ticket_type_id = t.ticket_type_id
        LEFT JOIN payments p ON p.booking_id = b.booking_id
        WHERE {W} GROUP BY e.event_id, e.title, e.status ORDER BY revenue DESC""", sc)
    recent = sql_all(f"""SELECT b.booking_id, u.name, u.email, e.title, t.type_name, b.quantity, b.total_amount,
        b.status, b.booking_date, p.method, p.payment_status
        FROM bookings b JOIN users u ON b.user_id = u.user_id
        JOIN ticket_types t ON b.ticket_type_id = t.ticket_type_id JOIN events e ON t.event_id = e.event_id
        LEFT JOIN payments p ON p.booking_id = b.booking_id WHERE {W}
        ORDER BY b.booking_id DESC LIMIT 10""", sc)
    methods = sql_all(f"""SELECT p.method, COUNT(*) n, SUM(p.amount) total FROM payments p
        JOIN bookings b ON p.booking_id = b.booking_id JOIN ticket_types t ON b.ticket_type_id = t.ticket_type_id
        JOIN events e ON t.event_id = e.event_id WHERE {W} GROUP BY p.method""", sc)
    extra = {}
    if role == "admin":
        extra["top"] = sql_all("""SELECT u.name, COUNT(*) n, SUM(b.total_amount) spent FROM bookings b
            JOIN users u ON b.user_id = u.user_id WHERE b.status='confirmed' GROUP BY u.user_id, u.name
            ORDER BY spent DESC LIMIT 5""")
        extra["all_users"] = sql_all("""SELECT u.user_id, u.name, u.email, u.role, COUNT(b.booking_id) bookings
            FROM users u LEFT JOIN bookings b ON b.user_id = u.user_id GROUP BY u.user_id, u.name, u.email, u.role""")
        extra["logs"] = list(mongo.activity_logs.find().sort("timestamp", -1).limit(8))
    mx = max([float(x["revenue"]) for x in sales] + [1])
    return render_template("admin.html", role=role, kpi=kpi, sales=sales, recent=recent, methods=methods,
                           mx=mx, ratings=avg_ratings(), **extra)


@app.route("/admin/status/<int:eid>", methods=["POST"])
def set_status(eid):
    role = current_role()
    own = sql_all("SELECT organizer_id FROM events WHERE event_id = %s", (eid,))
    if role not in ("admin", "organizer") or not own or (role == "organizer" and own[0]["organizer_id"] != session["uid"]):
        flash("You can only change the status of your own events.", "error")
        return redirect(url_for("index"))
    st = request.form["status"]
    if st in ("upcoming", "ongoing", "completed", "cancelled"):
        sql_exec("UPDATE events SET status = %s WHERE event_id = %s", (st, eid))
        log(session["uid"], "EVENT_STATUS_CHANGED", event_id=eid, status=st)
        flash(f"Event #{eid} marked {st}.", "ok")
    return redirect(request.referrer or url_for("manage"))


# ---------- templates ----------
BASE = '<!doctype html>\n<html lang="en">\n<head>\n  <meta charset="utf-8">\n  <title>EventHub - Event Management &amp; Ticketing</title>\n  <meta name="viewport" content="width=device-width, initial-scale=1">\n  <link rel="preconnect" href="https://fonts.googleapis.com">\n  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">\n  <style>\n    :root {\n      --primary: #4f46e5;\n      --primary-dark: #4338ca;\n      --primary-light: #eef2ff;\n      --primary-gradient: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);\n      --accent: #06b6d4;\n      --surface: #ffffff;\n      --bg: #f8fafc;\n      --text: #0f172a;\n      --text-muted: #64748b;\n      --border: #e2e8f0;\n      --border-focus: #818cf8;\n      --success: #10b981;\n      --success-bg: #ecfdf5;\n      --success-text: #065f46;\n      --danger: #ef4444;\n      --danger-bg: #fef2f2;\n      --danger-text: #991b1b;\n      --warning: #f59e0b;\n      --warning-bg: #fffbeb;\n      --warning-text: #92400e;\n      --info: #3b82f6;\n      --info-bg: #eff6ff;\n      --info-text: #1e40af;\n      --radius: 12px;\n      --radius-sm: 8px;\n      --radius-full: 9999px;\n      --shadow-xs: 0 1px 2px 0 rgb(0 0 0 / 0.05);\n      --shadow-sm: 0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1);\n      --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.08), 0 2px 4px -2px rgb(0 0 0 / 0.08);\n      --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.08), 0 4px 6px -4px rgb(0 0 0 / 0.08);\n      --transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);\n    }\n    * { box-sizing: border-box; }\n    body {\n      margin: 0;\n      font-family: \'Inter\', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;\n      background: var(--bg);\n      color: var(--text);\n      line-height: 1.5;\n      -webkit-font-smoothing: antialiased;\n    }\n    .svg-icon {\n      display: inline-block;\n      vertical-align: middle;\n      flex-shrink: 0;\n    }\n    /* Navbar */\n    header {\n      position: sticky;\n      top: 0;\n      z-index: 50;\n      background: rgba(255, 255, 255, 0.96);\n      backdrop-filter: blur(10px);\n      border-bottom: 1px solid var(--border);\n      box-shadow: var(--shadow-xs);\n    }\n    .nav-container {\n      max-width: 1200px;\n      margin: 0 auto;\n      padding: 12px 24px;\n      display: flex;\n      gap: 12px;\n      align-items: center;\n      justify-content: space-between;\n      flex-wrap: wrap;\n    }\n    .brand-wrap {\n      display: flex;\n      align-items: center;\n      gap: 10px;\n      text-decoration: none;\n    }\n    .brand-logo {\n      width: 36px;\n      height: 36px;\n      border-radius: 10px;\n      background: var(--primary-gradient);\n      display: flex;\n      align-items: center;\n      justify-content: center;\n      color: #fff;\n      box-shadow: 0 4px 10px rgba(79, 70, 229, 0.3);\n    }\n    .brand-title {\n      font-size: 20px;\n      font-weight: 800;\n      background: var(--primary-gradient);\n      -webkit-background-clip: text;\n      color: transparent;\n      letter-spacing: -0.02em;\n    }\n    .brand-sub {\n      font-size: 11px;\n      background: var(--primary-light);\n      color: var(--primary);\n      padding: 2px 7px;\n      border-radius: var(--radius-full);\n      font-weight: 600;\n      margin-left: 6px;\n    }\n    .nav-links {\n      display: flex;\n      align-items: center;\n      gap: 4px;\n      flex-wrap: wrap;\n    }\n    .nav-link {\n      display: inline-flex;\n      align-items: center;\n      gap: 7px;\n      color: var(--text-muted);\n      text-decoration: none;\n      font-size: 14px;\n      font-weight: 600;\n      padding: 8px 14px;\n      border-radius: var(--radius-sm);\n      transition: var(--transition);\n    }\n    .nav-link:hover, .nav-link.active {\n      color: var(--primary);\n      background: var(--primary-light);\n    }\n    .nav-auth {\n      display: flex;\n      align-items: center;\n      gap: 8px;\n    }\n    .user-pill {\n      display: inline-flex;\n      align-items: center;\n      gap: 8px;\n      background: #f1f5f9;\n      border: 1px solid var(--border);\n      padding: 5px 12px 5px 8px;\n      border-radius: var(--radius-full);\n      font-size: 13px;\n      font-weight: 600;\n      color: var(--text);\n    }\n    .user-avatar {\n      width: 24px;\n      height: 24px;\n      border-radius: 50%;\n      background: var(--primary);\n      color: #fff;\n      display: flex;\n      align-items: center;\n      justify-content: center;\n      font-size: 11px;\n      font-weight: 700;\n    }\n    .role-badge {\n      font-size: 10px;\n      text-transform: uppercase;\n      font-weight: 700;\n      padding: 2px 8px;\n      border-radius: var(--radius-full);\n      letter-spacing: 0.04em;\n    }\n    .role-admin { background: #fae8ff; color: #86198f; border: 1px solid #f0abfc; }\n    .role-organizer { background: #e0e7ff; color: #3730a3; border: 1px solid #a5b4fc; }\n    .role-customer { background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; }\n    \n    /* Layout */\n    main {\n      max-width: 1200px;\n      margin: 28px auto;\n      padding: 0 20px;\n    }\n    \n    /* Toast messages */\n    .msg-box {\n      margin-bottom: 20px;\n    }\n    .msg {\n      display: flex;\n      align-items: center;\n      gap: 10px;\n      padding: 12px 18px;\n      border-radius: var(--radius);\n      font-size: 14px;\n      font-weight: 500;\n      margin-bottom: 10px;\n      box-shadow: var(--shadow-xs);\n      animation: fadeIn 0.3s ease;\n    }\n    .msg.ok {\n      background: var(--success-bg);\n      color: var(--success-text);\n      border: 1px solid #a7f3d0;\n    }\n    .msg.error {\n      background: var(--danger-bg);\n      color: var(--danger-text);\n      border: 1px solid #fecaca;\n    }\n    @keyframes fadeIn {\n      from { opacity: 0; transform: translateY(-4px); }\n      to { opacity: 1; transform: translateY(0); }\n    }\n    \n    /* Cards & Containers */\n    .card {\n      background: var(--surface);\n      border: 1px solid var(--border);\n      border-radius: var(--radius);\n      padding: 24px;\n      box-shadow: var(--shadow-sm);\n      transition: var(--transition);\n    }\n    .card:hover {\n      box-shadow: var(--shadow-md);\n    }\n    .card h1, .card h2, .card h3 {\n      margin-top: 0;\n      color: var(--text);\n    }\n    \n    /* Buttons */\n    .btn {\n      display: inline-flex;\n      align-items: center;\n      justify-content: center;\n      gap: 8px;\n      font-family: inherit;\n      font-size: 14px;\n      font-weight: 600;\n      padding: 9px 18px;\n      border-radius: var(--radius-sm);\n      border: 1px solid transparent;\n      cursor: pointer;\n      text-decoration: none;\n      transition: var(--transition);\n      background: var(--primary-gradient);\n      color: #ffffff;\n      box-shadow: 0 2px 6px rgba(79, 70, 229, 0.25);\n    }\n    .btn:hover {\n      opacity: 0.95;\n      transform: translateY(-1px);\n      box-shadow: 0 4px 12px rgba(79, 70, 229, 0.35);\n      color: #ffffff;\n    }\n    .btn-secondary {\n      background: #ffffff;\n      color: var(--text);\n      border-color: var(--border);\n      box-shadow: var(--shadow-xs);\n    }\n    .btn-secondary:hover {\n      background: #f8fafc;\n      color: var(--primary);\n      border-color: var(--border-focus);\n      box-shadow: var(--shadow-sm);\n    }\n    .btn-danger {\n      background: var(--danger);\n      color: #ffffff;\n      box-shadow: 0 2px 6px rgba(239, 68, 68, 0.25);\n    }\n    .btn-danger:hover {\n      background: #dc2626;\n      box-shadow: 0 4px 12px rgba(239, 68, 68, 0.35);\n    }\n    .btn-sm {\n      padding: 5px 12px;\n      font-size: 13px;\n      border-radius: 6px;\n    }\n    .btn-outline {\n      background: transparent;\n      border: 1px solid var(--border);\n      color: var(--text-muted);\n    }\n    .btn-outline:hover {\n      border-color: var(--primary);\n      color: var(--primary);\n      background: var(--primary-light);\n    }\n\n    /* Form Controls */\n    input, select, textarea {\n      font-family: inherit;\n      font-size: 14px;\n      color: var(--text);\n      background: #ffffff;\n      border: 1px solid var(--border);\n      border-radius: var(--radius-sm);\n      padding: 10px 14px;\n      outline: none;\n      transition: var(--transition);\n      width: 100%;\n    }\n    input:focus, select:focus, textarea:focus {\n      border-color: var(--primary);\n      box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.15);\n    }\n    label {\n      display: block;\n      font-size: 13px;\n      font-weight: 600;\n      color: var(--text);\n      margin-bottom: 6px;\n    }\n\n    /* Badges */\n    .badge {\n      display: inline-flex;\n      align-items: center;\n      gap: 5px;\n      font-size: 12px;\n      font-weight: 600;\n      padding: 3px 10px;\n      border-radius: var(--radius-full);\n      text-transform: capitalize;\n    }\n    .badge.confirmed, .badge.success, .badge.upcoming {\n      background: var(--success-bg);\n      color: var(--success-text);\n      border: 1px solid #a7f3d0;\n    }\n    .badge.cancelled, .badge.failed {\n      background: var(--danger-bg);\n      color: var(--danger-text);\n      border: 1px solid #fecaca;\n    }\n    .badge.refunded, .badge.pending {\n      background: var(--warning-bg);\n      color: var(--warning-text);\n      border: 1px solid #fde68a;\n    }\n    .badge.completed {\n      background: #f1f5f9;\n      color: #475569;\n      border: 1px solid #cbd5e1;\n    }\n    .badge.ongoing {\n      background: var(--info-bg);\n      color: var(--info-text);\n      border: 1px solid #bfdbfe;\n    }\n    \n    /* Tables */\n    .table-wrap {\n      background: #ffffff;\n      border: 1px solid var(--border);\n      border-radius: var(--radius);\n      overflow-x: auto;\n      box-shadow: var(--shadow-xs);\n    }\n    table {\n      width: 100%;\n      border-collapse: collapse;\n      text-align: left;\n    }\n    th {\n      background: #f8fafc;\n      color: var(--text-muted);\n      font-size: 12px;\n      font-weight: 700;\n      text-transform: uppercase;\n      letter-spacing: 0.05em;\n      padding: 12px 16px;\n      border-bottom: 1px solid var(--border);\n    }\n    td {\n      padding: 14px 16px;\n      border-bottom: 1px solid var(--border);\n      font-size: 14px;\n      vertical-align: middle;\n    }\n    tr:last-child td {\n      border-bottom: 0;\n    }\n    tr:hover td {\n      background: #fcfcfd;\n    }\n\n    /* Grids */\n    .grid {\n      display: grid;\n      grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));\n      gap: 20px;\n    }\n    .two-col {\n      display: grid;\n      grid-template-columns: 2fr 1fr;\n      gap: 20px;\n    }\n    @media(max-width: 860px) {\n      .two-col {\n        grid-template-columns: 1fr;\n      }\n    }\n\n    /* Footer */\n    footer {\n      margin-top: 60px;\n      padding: 30px 20px;\n      text-align: center;\n      color: var(--text-muted);\n      font-size: 13px;\n      border-top: 1px solid var(--border);\n      background: #ffffff;\n    }\n    .footer-content {\n      display: flex;\n      align-items: center;\n      justify-content: center;\n      gap: 10px;\n      flex-wrap: wrap;\n    }\n    \n    .text-muted { color: var(--text-muted); }\n    .text-success { color: var(--success); }\n    .text-danger { color: var(--danger); }\n    .text-primary { color: var(--primary); }\n    .fw-bold { font-weight: 700; }\n  </style>\n</head>\n<body>\n  <header>\n    <div class="nav-container">\n      <a class="brand-wrap" href="/">\n        <div class="brand-logo">{{ icon(\'ticket\', 20) }}</div>\n        <div>\n          <span class="brand-title">EventHub</span>\n          <span class="brand-sub">DBMS Project</span>\n        </div>\n      </a>\n      \n      <nav class="nav-links">\n        <a class="nav-link" href="/">{{ icon(\'calendar\', 16) }} <span>Events</span></a>\n        {% if not me or me.role == \'customer\' %}\n          <a class="nav-link" href="/bookings">{{ icon(\'ticket\', 16) }} <span>My Bookings</span></a>\n        {% endif %}\n        {% if me and me.role in [\'admin\', \'organizer\'] %}\n          <a class="nav-link" href="/admin">{{ icon(\'dashboard\', 16) }} <span>Dashboard</span></a>\n          <a class="nav-link" href="/manage">{{ icon(\'calendar\', 16) }} <span>Manage Events</span></a>\n          <a class="nav-link" href="/checkin">{{ icon(\'checkin\', 16) }} <span>Check-in</span></a>\n          {% if me.role == \'admin\' %}\n            <a class="nav-link" href="/admin/users">{{ icon(\'users\', 16) }} <span>Users &amp; Venues</span></a>\n          {% endif %}\n        {% endif %}\n      </nav>\n\n      <div class="nav-auth">\n        {% if me %}\n          <div class="user-pill">\n            <div class="user-avatar">{{ me.name[0]|upper }}</div>\n            <span>{{ me.name }}</span>\n            <span class="role-badge role-{{ me.role }}">{{ me.role }}</span>\n          </div>\n          <a class="nav-link" href="/logout" title="Logout">{{ icon(\'logout\', 16) }} <span>Logout</span></a>\n        {% else %}\n          <a class="nav-link" href="/login">{{ icon(\'login\', 16) }} <span>Login</span></a>\n          <a class="btn btn-sm" href="/register">{{ icon(\'user-plus\', 15) }} <span>Register</span></a>\n        {% endif %}\n      </div>\n    </div>\n  </header>\n\n  <main>\n    {% with messages = get_flashed_messages(with_categories=true) %}\n      {% if messages %}\n        <div class="msg-box">\n          {% for category, msg in messages %}\n            <div class="msg {{ category }}">\n              {% if category == \'ok\' %}\n                {{ icon(\'check-circle\', 18) }}\n              {% else %}\n                {{ icon(\'x-circle\', 18) }}\n              {% endif %}\n              <span>{{ msg }}</span>\n            </div>\n          {% endfor %}\n        </div>\n      {% endif %}\n    {% endwith %}\n\n    {% block c %}{% endblock %}\n  </main>\n\n  <footer>\n    <div class="footer-content">\n      <b>EventHub Ticketing System</b> &middot;\n      <span>MySQL (Relational / Triggers / Stored Procedures)</span> &middot;\n      <span>MongoDB (Unstructured / Logs / Reviews)</span> &middot;\n      <span>Flask Backend</span>\n    </div>\n  </footer>\n</body>\n</html>'

INDEX = '{% extends "base.html" %}{% block c %}\n<style>\n  .hero-banner {\n    background: var(--primary-gradient);\n    border-radius: var(--radius);\n    color: #ffffff;\n    padding: 40px;\n    margin-bottom: 28px;\n    box-shadow: var(--shadow-lg);\n    position: relative;\n    overflow: hidden;\n  }\n  .hero-banner::after {\n    content: \'\';\n    position: absolute;\n    right: -30px;\n    bottom: -30px;\n    width: 240px;\n    height: 240px;\n    background: radial-gradient(circle, rgba(255,255,255,0.12) 0%, rgba(255,255,255,0) 70%);\n    border-radius: 50%;\n  }\n  .hero-banner h1 {\n    font-size: 32px;\n    font-weight: 800;\n    margin: 0 0 10px;\n    letter-spacing: -0.02em;\n  }\n  .hero-banner p {\n    font-size: 16px;\n    opacity: 0.9;\n    max-width: 600px;\n    margin: 0 0 24px;\n  }\n  .search-form {\n    display: flex;\n    gap: 10px;\n    max-width: 540px;\n  }\n  .search-input-wrap {\n    flex: 1;\n    position: relative;\n  }\n  .search-input-wrap .svg-icon {\n    position: absolute;\n    left: 14px;\n    top: 50%;\n    transform: translateY(-50%);\n    color: var(--text-muted);\n  }\n  .search-input-wrap input {\n    padding-left: 42px;\n    border-radius: var(--radius-sm);\n    border: 0;\n    height: 46px;\n    font-size: 15px;\n    box-shadow: 0 4px 12px rgba(0,0,0,0.1);\n  }\n  .search-btn {\n    background: #0f172a;\n    color: #ffffff;\n    border: 0;\n    padding: 0 24px;\n    font-weight: 600;\n    border-radius: var(--radius-sm);\n    cursor: pointer;\n    transition: var(--transition);\n  }\n  .search-btn:hover {\n    background: #1e293b;\n  }\n\n  /* Admin/Org shortcuts in Hero */\n  .portal-tiles {\n    display: grid;\n    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));\n    gap: 14px;\n    margin-top: 10px;\n  }\n  .portal-tile {\n    background: rgba(255, 255, 255, 0.15);\n    border: 1px solid rgba(255, 255, 255, 0.25);\n    backdrop-filter: blur(8px);\n    border-radius: var(--radius);\n    padding: 18px;\n    color: #ffffff;\n    text-decoration: none;\n    transition: var(--transition);\n    display: flex;\n    align-items: flex-start;\n    gap: 14px;\n  }\n  .portal-tile:hover {\n    background: rgba(255, 255, 255, 0.25);\n    transform: translateY(-2px);\n    color: #ffffff;\n  }\n  .tile-icon-box {\n    width: 42px;\n    height: 42px;\n    border-radius: 10px;\n    background: rgba(255,255,255,0.2);\n    display: flex;\n    align-items: center;\n    justify-content: center;\n    flex-shrink: 0;\n  }\n  .tile-info b {\n    display: block;\n    font-size: 15px;\n    margin-bottom: 2px;\n  }\n  .tile-info span {\n    font-size: 12px;\n    opacity: 0.85;\n  }\n\n  /* Metric counters */\n  .stats-grid {\n    display: grid;\n    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));\n    gap: 16px;\n    margin-bottom: 28px;\n  }\n  .stat-card {\n    background: var(--surface);\n    border: 1px solid var(--border);\n    border-radius: var(--radius);\n    padding: 18px 20px;\n    display: flex;\n    align-items: center;\n    gap: 16px;\n    box-shadow: var(--shadow-xs);\n  }\n  .stat-icon {\n    width: 46px;\n    height: 46px;\n    border-radius: 12px;\n    display: flex;\n    align-items: center;\n    justify-content: center;\n    color: #ffffff;\n  }\n  .stat-icon.live { background: linear-gradient(135deg, #10b981, #059669); }\n  .stat-icon.venues { background: linear-gradient(135deg, #6366f1, #4f46e5); }\n  .stat-icon.cities { background: linear-gradient(135deg, #06b6d4, #0891b2); }\n  .stat-icon.sold { background: linear-gradient(135deg, #f59e0b, #d97706); }\n  .stat-num {\n    font-size: 24px;\n    font-weight: 800;\n    color: var(--text);\n    line-height: 1.1;\n  }\n  .stat-label {\n    font-size: 12px;\n    color: var(--text-muted);\n    font-weight: 500;\n    text-transform: uppercase;\n    letter-spacing: 0.04em;\n  }\n\n  /* Category chips */\n  .chips-bar {\n    display: flex;\n    gap: 8px;\n    overflow-x: auto;\n    padding-bottom: 6px;\n    margin-bottom: 24px;\n  }\n  .chip {\n    display: inline-flex;\n    align-items: center;\n    gap: 8px;\n    padding: 8px 18px;\n    background: var(--surface);\n    border: 1px solid var(--border);\n    border-radius: var(--radius-full);\n    font-size: 13px;\n    font-weight: 600;\n    color: var(--text-muted);\n    text-decoration: none;\n    transition: var(--transition);\n    white-space: nowrap;\n  }\n  .chip:hover, .chip.active {\n    background: var(--primary);\n    color: #ffffff;\n    border-color: var(--primary);\n    box-shadow: 0 2px 8px rgba(79, 70, 229, 0.25);\n  }\n\n  /* Event Cards */\n  .event-card {\n    background: var(--surface);\n    border: 1px solid var(--border);\n    border-radius: var(--radius);\n    overflow: hidden;\n    display: flex;\n    flex-direction: column;\n    box-shadow: var(--shadow-sm);\n    transition: var(--transition);\n  }\n  .event-card:hover {\n    transform: translateY(-4px);\n    box-shadow: var(--shadow-lg);\n    border-color: #cbd5e1;\n  }\n  .event-header {\n    background: linear-gradient(135deg, #f8fafc 0%, #edf2f7 100%);\n    padding: 20px 22px;\n    display: flex;\n    align-items: center;\n    justify-content: space-between;\n    border-bottom: 1px solid var(--border);\n  }\n  .cat-badge {\n    display: inline-flex;\n    align-items: center;\n    gap: 8px;\n    font-size: 13px;\n    font-weight: 700;\n    color: var(--primary);\n    background: #ffffff;\n    padding: 6px 14px;\n    border-radius: var(--radius-full);\n    border: 1px solid var(--border);\n    box-shadow: var(--shadow-xs);\n  }\n  .event-date-badge {\n    background: #ffffff;\n    border: 1px solid var(--border);\n    border-radius: 10px;\n    padding: 4px 12px;\n    text-align: center;\n    line-height: 1.1;\n    box-shadow: var(--shadow-xs);\n  }\n  .event-date-badge .day {\n    font-size: 20px;\n    font-weight: 800;\n    color: var(--primary);\n  }\n  .event-date-badge .month {\n    font-size: 11px;\n    text-transform: uppercase;\n    font-weight: 700;\n    color: var(--text-muted);\n  }\n  .event-body {\n    padding: 22px;\n    flex: 1;\n    display: flex;\n    flex-direction: column;\n  }\n  .event-title {\n    font-size: 18px;\n    font-weight: 700;\n    margin: 0 0 12px;\n    color: var(--text);\n  }\n  .event-meta {\n    font-size: 13px;\n    color: var(--text-muted);\n    display: flex;\n    flex-direction: column;\n    gap: 6px;\n    margin-bottom: 14px;\n  }\n  .meta-row {\n    display: flex;\n    align-items: center;\n    gap: 7px;\n  }\n  .tag-pill {\n    display: inline-block;\n    background: #f1f5f9;\n    color: #475569;\n    font-size: 11px;\n    font-weight: 600;\n    padding: 2px 8px;\n    border-radius: 6px;\n    margin: 0 4px 4px 0;\n  }\n  .event-footer {\n    margin-top: auto;\n    padding-top: 16px;\n    border-top: 1px solid var(--border);\n    display: flex;\n    align-items: center;\n    justify-content: space-between;\n  }\n  .price-tag {\n    font-size: 17px;\n    font-weight: 800;\n    color: var(--text);\n  }\n\n  /* Step guide */\n  .steps-grid {\n    display: grid;\n    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));\n    gap: 20px;\n    margin-top: 16px;\n  }\n  .step-card {\n    background: var(--surface);\n    border: 1px solid var(--border);\n    border-radius: var(--radius);\n    padding: 24px;\n    display: flex;\n    gap: 16px;\n    align-items: flex-start;\n  }\n  .step-num {\n    width: 40px;\n    height: 40px;\n    border-radius: 12px;\n    background: var(--primary-light);\n    color: var(--primary);\n    display: flex;\n    align-items: center;\n    justify-content: center;\n    font-weight: 800;\n    font-size: 16px;\n    flex-shrink: 0;\n  }\n</style>\n\n{% if me and me.role in [\'admin\', \'organizer\'] %}\n  <div class="hero-banner">\n    <h1>Welcome back, {{ me.name }}</h1>\n    <p>{{ \'Administrator Console: Full management of events, users, venues, system metrics, and sales.\' if me.role == \'admin\' else \'Organizer Console: Create new events, monitor live bookings, and validate attendee tickets.\' }}</p>\n    \n    <div class="portal-tiles">\n      <a class="portal-tile" href="/admin">\n        <div class="tile-icon-box">{{ icon(\'dashboard\', 22) }}</div>\n        <div class="tile-info">\n          <b>Dashboard</b>\n          <span>Sales &amp; Analytics</span>\n        </div>\n      </a>\n      <a class="portal-tile" href="/manage">\n        <div class="tile-icon-box">{{ icon(\'calendar\', 22) }}</div>\n        <div class="tile-info">\n          <b>Manage Events</b>\n          <span>Create &amp; Status</span>\n        </div>\n      </a>\n      <a class="portal-tile" href="/checkin">\n        <div class="tile-icon-box">{{ icon(\'checkin\', 22) }}</div>\n        <div class="tile-info">\n          <b>Ticket Check-in</b>\n          <span>Scanner &amp; Validation</span>\n        </div>\n      </a>\n      {% if me.role == \'admin\' %}\n        <a class="portal-tile" href="/admin/users">\n          <div class="tile-icon-box">{{ icon(\'users\', 22) }}</div>\n          <div class="tile-info">\n            <b>Users &amp; Venues</b>\n            <span>Roles &amp; Capacity</span>\n          </div>\n        </a>\n      {% endif %}\n    </div>\n  </div>\n{% else %}\n  <div class="hero-banner">\n    <h1>Discover events. Book tickets. Walk right in.</h1>\n    <p>Concerts, conferences, comedy shows and tech festivals. Seamless booking with instant QR e-ticket delivery.</p>\n    \n    <form class="search-form" method="get" action="/">\n      <div class="search-input-wrap">\n        {{ icon(\'search\', 18) }}\n        <input name="q" value="{{ q }}" placeholder="Search by event title or city...">\n      </div>\n      <button class="search-btn" type="submit">Search</button>\n    </form>\n  </div>\n{% endif %}\n\n<div class="stats-grid">\n  <div class="stat-card">\n    <div class="stat-icon live">{{ icon(\'activity\', 24) }}</div>\n    <div>\n      <div class="stat-num">{{ stats.live }}</div>\n      <div class="stat-label">Live Events</div>\n    </div>\n  </div>\n  <div class="stat-card">\n    <div class="stat-icon venues">{{ icon(\'building\', 24) }}</div>\n    <div>\n      <div class="stat-num">{{ stats.venues }}</div>\n      <div class="stat-label">Partner Venues</div>\n    </div>\n  </div>\n  <div class="stat-card">\n    <div class="stat-icon cities">{{ icon(\'map-pin\', 24) }}</div>\n    <div>\n      <div class="stat-num">{{ stats.cities }}</div>\n      <div class="stat-label">Cities Covered</div>\n    </div>\n  </div>\n  <div class="stat-card">\n    <div class="stat-icon sold">{{ icon(\'ticket\', 24) }}</div>\n    <div>\n      <div class="stat-num">{{ stats.sold }}</div>\n      <div class="stat-label">Tickets Sold</div>\n    </div>\n  </div>\n</div>\n\n<div class="chips-bar">\n  <a class="chip {{ \'active\' if not cat }}" href="/">\n    {{ icon(\'compass\', 16) }} <span>All Events</span>\n  </a>\n  {% for c in cats %}\n    <a class="chip {{ \'active\' if cat == c }}" href="/?cat={{ c }}">\n      {{ cat_icon(c, 16) }} <span>{{ c }}</span>\n    </a>\n  {% endfor %}\n</div>\n\n{% for section_title, event_list in [(\'Upcoming & Live Events\', upcoming), (\'Past Events\', past)] %}\n  {% if event_list %}\n    <h2 style="margin: 28px 0 16px; font-size: 22px; font-weight: 800; display: flex; align-items: center; gap: 8px;">\n      {{ icon(\'calendar\', 22) }} <span>{{ section_title }}</span>\n    </h2>\n    \n    <div class="grid" style="margin-bottom: 36px;">\n      {% for e in event_list %}\n        <div class="event-card">\n          <div class="event-header">\n            <span class="cat-badge">{{ cat_icon(e.category, 16) }} {{ e.category }}</span>\n            <div class="event-date-badge">\n              <div class="day">{{ e.event_date.strftime(\'%d\') }}</div>\n              <div class="month">{{ e.event_date.strftime(\'%b\') }}</div>\n            </div>\n          </div>\n          \n          <div class="event-body">\n            <h3 class="event-title">{{ e.title }}</h3>\n            \n            <div class="event-meta">\n              <div class="meta-row">\n                {{ icon(\'clock\', 15) }}\n                <span>{{ e.event_date.strftime(\'%a, %I:%M %p\') }}</span>\n              </div>\n              <div class="meta-row">\n                {{ icon(\'map-pin\', 15) }}\n                <span>{{ e.venue_name }}, {{ e.city }}</span>\n              </div>\n            </div>\n\n            <div style="margin-bottom: 12px;">\n              {% for t in tags.get(e.event_id, []) %}\n                <span class="tag-pill">{{ t }}</span>\n              {% endfor %}\n            </div>\n\n            <div style="margin-bottom: 16px; display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">\n              {% set r = ratings.get(e.event_id) %}\n              {% if r %}\n                <div style="display: inline-flex; align-items: center; gap: 4px;">\n                  {{ stars(r[0]) }}\n                  <span style="font-weight: 700; font-size: 13px; margin-left: 4px;">{{ r[0] }}</span>\n                  <span class="text-muted" style="font-size: 12px;">({{ r[1] }})</span>\n                </div>\n              {% else %}\n                <span class="text-muted" style="font-size: 12px;">No reviews yet</span>\n              {% endif %}\n              \n              <span class="badge {{ e.status }}">{{ e.status }}</span>\n              {% if e.status in [\'upcoming\', \'ongoing\'] %}\n                {% if e.seats_left == 0 %}\n                  <span class="badge cancelled">Sold Out</span>\n                {% elif e.seats_left <= 20 %}\n                  <span class="badge refunded">{{ e.seats_left }} left</span>\n                {% endif %}\n              {% endif %}\n            </div>\n\n            <div class="event-footer">\n              <div class="price-tag">\n                <span style="font-size: 12px; color: var(--text-muted); font-weight: 500; display: block;">From</span>\n                Rs. {{ e.min_price }}\n              </div>\n              \n              <div>\n                {% if me and me.role in [\'admin\', \'organizer\'] %}\n                  <a class="btn btn-secondary btn-sm" href="/event/{{ e.event_id }}">{{ icon(\'eye\', 14) }} Details</a>\n                  <a class="btn btn-secondary btn-sm" href="/event/{{ e.event_id }}/attendees">{{ icon(\'users\', 14) }} Attendees</a>\n                {% elif e.status in [\'upcoming\', \'ongoing\'] and e.seats_left > 0 %}\n                  <a class="btn btn-sm" href="/event/{{ e.event_id }}">{{ icon(\'ticket\', 14) }} Book Now</a>\n                {% else %}\n                  <a class="btn btn-secondary btn-sm" href="/event/{{ e.event_id }}">{{ icon(\'eye\', 14) }} View Details</a>\n                {% endif %}\n              </div>\n            </div>\n          </div>\n        </div>\n      {% endfor %}\n    </div>\n  {% endif %}\n{% endfor %}\n\n{% if not upcoming and not past %}\n  <div class="card" style="text-align: center; padding: 48px 20px;">\n    {{ icon(\'search\', 40) }}\n    <h3 style="margin: 14px 0 6px;">No events found</h3>\n    <p class="text-muted">No events matched your search query. Try clearing the filter or searching for another term.</p>\n    <a class="btn btn-secondary" href="/">Reset Search</a>\n  </div>\n{% endif %}\n\n{% if not me or me.role == \'customer\' %}\n  <h2 style="margin: 40px 0 14px; font-size: 22px; font-weight: 800; display: flex; align-items: center; gap: 8px;">\n    {{ icon(\'compass\', 22) }} <span>How EventHub Works</span>\n  </h2>\n  \n  <div class="steps-grid">\n    <div class="step-card">\n      <div class="step-num">1</div>\n      <div>\n        <h4 style="margin: 0 0 6px; font-size: 16px;">Pick an Event</h4>\n        <p class="text-muted" style="margin: 0; font-size: 13px;">Browse curated concerts, tech summits, sports and conferences with real-time seat inventory.</p>\n      </div>\n    </div>\n    <div class="step-card">\n      <div class="step-num">2</div>\n      <div>\n        <h4 style="margin: 0 0 6px; font-size: 16px;">Fast UPI Payment</h4>\n        <p class="text-muted" style="margin: 0; font-size: 13px;">Instant seat locking with transactional safety, rollback support, and simulated UPI QR checkout.</p>\n      </div>\n    </div>\n    <div class="step-card">\n      <div class="step-num">3</div>\n      <div>\n        <h4 style="margin: 0 0 6px; font-size: 16px;">Instant QR E-Ticket</h4>\n        <p class="text-muted" style="margin: 0; font-size: 13px;">Download or print your secure unique e-ticket for frictionless check-in at the venue entrance.</p>\n      </div>\n    </div>\n  </div>\n{% endif %}\n{% endblock %}'

EVENT = '{% extends "base.html" %}{% block c %}\n<div style="margin-bottom: 18px;">\n  <a class="btn btn-secondary btn-sm" href="/">&larr; Back to Events</a>\n</div>\n\n<div class="card" style="margin-bottom: 24px;">\n  <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap;">\n    <div>\n      <span class="badge" style="background: var(--primary-light); color: var(--primary); margin-bottom: 8px;">\n        {{ cat_icon(e.category, 14) }} {{ e.category }}\n      </span>\n      <h1 style="margin: 4px 0 10px; font-size: 28px; font-weight: 800;">{{ e.title }}</h1>\n      <div class="text-muted" style="font-size: 14px; display: flex; flex-wrap: wrap; gap: 16px;">\n        <span>{{ icon(\'clock\', 15) }} {{ e.event_date.strftime(\'%d %b %Y, %I:%M %p\') }}</span>\n        <span>{{ icon(\'map-pin\', 15) }} {{ e.venue_name }}, {{ e.city }} (Capacity: {{ e.capacity }})</span>\n        <span>{{ icon(\'user\', 15) }} Organizer: <b>{{ e.organizer }}</b></span>\n      </div>\n    </div>\n    <div>\n      <span class="badge {{ e.status }}" style="font-size: 13px; padding: 6px 14px;">{{ e.status }}</span>\n    </div>\n  </div>\n\n  <hr style="border: 0; border-top: 1px solid var(--border); margin: 20px 0;">\n\n  <div style="font-size: 15px; line-height: 1.7; color: #334155; margin-bottom: 20px;">\n    {{ d.description or \'No detailed description provided for this event.\' }}\n  </div>\n\n  <div style="margin-bottom: 18px;">\n    {% for t in d.tags %}\n      <span class="badge" style="background: #f1f5f9; color: #475569; margin-right: 4px;">{{ t }}</span>\n    {% endfor %}\n  </div>\n\n  {% if d.speakers %}\n    <div style="background: #f8fafc; border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 16px; margin-bottom: 16px;">\n      <b style="display: block; margin-bottom: 8px; font-size: 14px;">Keynote Speakers:</b>\n      <div style="display: flex; gap: 12px; flex-wrap: wrap;">\n        {% for s in d.speakers %}\n          <div style="background: #ffffff; border: 1px solid var(--border); padding: 6px 12px; border-radius: 6px; font-size: 13px;">\n            <b>{{ s.name }}</b> <span class="text-muted">&middot; {{ s.topic }}</span>\n          </div>\n        {% endfor %}\n      </div>\n    </div>\n  {% endif %}\n\n  {% if d.schedule %}\n    <div style="background: #f8fafc; border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 16px; margin-bottom: 16px;">\n      <b style="display: block; margin-bottom: 8px; font-size: 14px;">Event Schedule:</b>\n      <div style="display: flex; flex-direction: column; gap: 6px;">\n        {% for s in d.schedule %}\n          <div style="font-size: 13px;">\n            <span style="font-weight: 700; color: var(--primary); min-width: 80px; display: inline-block;">{{ s.time }}</span>\n            <span>{{ s.session }}</span>\n          </div>\n        {% endfor %}\n      </div>\n    </div>\n  {% endif %}\n\n  {% if rating %}\n    <div style="display: flex; align-items: center; gap: 8px; margin-top: 10px;">\n      {{ stars(rating[0]) }}\n      <b>{{ rating[0] }}/5</b>\n      <span class="text-muted">from {{ rating[1] }} reviews</span>\n    </div>\n  {% endif %}\n</div>\n\n{% if me and me.role != \'customer\' %}\n  <div class="card" style="margin-bottom: 24px; border-left: 4px solid var(--primary);">\n    <h2 style="font-size: 18px; margin-bottom: 6px;">Staff Administration View</h2>\n    <p class="text-muted" style="margin-top: 0; font-size: 13px;">Ticket inventory and reservation telemetry for organizers and administrators.</p>\n    \n    <div class="table-wrap" style="margin-bottom: 16px;">\n      <table>\n        <thead>\n          <tr><th>Ticket Tier</th><th>Price</th><th>Availability</th></tr>\n        </thead>\n        <tbody>\n          {% for t in tickets %}\n            <tr>\n              <td><b>{{ t.type_name }}</b></td>\n              <td>Rs. {{ t.price }}</td>\n              <td>\n                <span class="badge {{ \'confirmed\' if t.available_qty > 0 else \'cancelled\' }}">\n                  {{ t.available_qty }} / {{ t.total_qty }} available\n                </span>\n              </td>\n            </tr>\n          {% endfor %}\n        </tbody>\n      </table>\n    </div>\n\n    <div style="display: flex; gap: 10px;">\n      <a class="btn btn-secondary btn-sm" href="/manage">{{ icon(\'calendar\', 14) }} Manage All Events</a>\n      <a class="btn btn-sm" href="/event/{{ e.event_id }}/attendees">{{ icon(\'users\', 14) }} View Attendees List</a>\n    </div>\n  </div>\n{% endif %}\n\n{% if (not me or me.role == \'customer\') and e.status in [\'upcoming\', \'ongoing\'] %}\n  <div class="card" style="margin-bottom: 24px;">\n    <h2 style="font-size: 20px; font-weight: 800; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n      {{ icon(\'ticket\', 20) }} <span>Select Tickets &amp; Book</span>\n    </h2>\n\n    <div class="table-wrap" style="margin-bottom: 20px;">\n      <table>\n        <thead>\n          <tr><th>Ticket Type</th><th>Price</th><th>Available Seats</th></tr>\n        </thead>\n        <tbody>\n          {% for t in tickets %}\n            <tr>\n              <td><b>{{ t.type_name }}</b></td>\n              <td style="font-weight: 700; color: var(--primary);">Rs. {{ t.price }}</td>\n              <td>\n                {% if t.available_qty > 0 %}\n                  <span class="badge confirmed">{{ t.available_qty }} seats left</span>\n                {% else %}\n                  <span class="badge cancelled">Sold Out</span>\n                {% endif %}\n              </td>\n            </tr>\n          {% endfor %}\n        </tbody>\n      </table>\n    </div>\n\n    <form method="post" action="/book" style="background: #f8fafc; border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 20px;">\n      <input type="hidden" name="event_id" value="{{ e.event_id }}">\n      \n      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 16px;">\n        <div>\n          <label>Select Ticket Tier</label>\n          <select name="ticket_type_id">\n            {% for t in tickets %}\n              <option value="{{ t.ticket_type_id }}" {{ \'disabled\' if t.available_qty == 0 }}>\n                {{ t.type_name }} - Rs. {{ t.price }} {{ \'(Sold Out)\' if t.available_qty == 0 else \'\' }}\n              </option>\n            {% endfor %}\n          </select>\n        </div>\n\n        <div>\n          <label>Quantity</label>\n          <input type="number" name="qty" value="1" min="1" max="10">\n        </div>\n\n        <div>\n          <label>Payment Method</label>\n          <select name="method">\n            <option value="UPI">UPI (QR Code)</option>\n            <option value="card">Credit / Debit Card</option>\n            <option value="netbanking">Net Banking</option>\n            <option value="cash">Cash at Venue</option>\n          </select>\n        </div>\n      </div>\n\n      <button class="btn" type="submit" style="width: 100%; height: 44px;">\n        {{ icon(\'ticket\', 18) }} Proceed to Reserve Seats\n      </button>\n    </form>\n  </div>\n{% elif not me or me.role == \'customer\' %}\n  <div class="card" style="margin-bottom: 24px; text-align: center; padding: 32px 20px;">\n    {{ icon(\'x-circle\', 36) }}\n    <h3 style="margin: 10px 0 4px;">Ticket Booking Closed</h3>\n    <p class="text-muted" style="margin: 0;">This event is currently {{ e.status }}, so new reservations are not available.</p>\n  </div>\n{% endif %}\n\n<div class="card">\n  <h2 style="font-size: 20px; font-weight: 800; margin-bottom: 16px; display: flex; align-items: center; gap: 8px;">\n    {{ icon(\'star\', 20) }} <span>Attendee Reviews</span>\n  </h2>\n\n  <div style="display: flex; flex-direction: column; gap: 12px; margin-bottom: 24px;">\n    {% for r in reviews %}\n      <div style="border-bottom: 1px solid var(--border); padding-bottom: 12px;">\n        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">\n          {{ stars(r.rating) }}\n          <b>{{ names.get(r.user_id, \'Verified Customer\') }}</b>\n        </div>\n        <p style="margin: 0; font-size: 14px; color: #334155;">{{ r.comment }}</p>\n      </div>\n    {% else %}\n      <p class="text-muted">No reviews yet for this event. Be the first to share your experience!</p>\n    {% endfor %}\n  </div>\n\n  {% if not me or me.role == \'customer\' %}\n    <form method="post" action="/review" style="background: #f8fafc; border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 18px;">\n      <input type="hidden" name="event_id" value="{{ e.event_id }}">\n      <h4 style="margin: 0 0 12px; font-size: 15px;">Add Your Review (Stored in MongoDB)</h4>\n      \n      <div style="display: flex; gap: 12px; flex-wrap: wrap;">\n        <div style="width: 130px;">\n          <label>Rating</label>\n          <select name="rating">\n            <option value="5">5 Stars</option>\n            <option value="4">4 Stars</option>\n            <option value="3">3 Stars</option>\n            <option value="2">2 Stars</option>\n            <option value="1">1 Star</option>\n          </select>\n        </div>\n        <div style="flex: 1; min-width: 240px;">\n          <label>Your Comment</label>\n          <input name="comment" placeholder="Write feedback about the event or venue..." required>\n        </div>\n      </div>\n      \n      <button class="btn btn-secondary btn-sm" type="submit" style="margin-top: 12px;">\n        Post Review\n      </button>\n    </form>\n  {% endif %}\n</div>\n{% endblock %}'

BOOKINGS = '{% extends "base.html" %}{% block c %}\n<h1 style="font-size: 26px; font-weight: 800; margin-bottom: 18px; display: flex; align-items: center; gap: 10px;">\n  {{ icon(\'ticket\', 24) }} <span>My Bookings</span>\n</h1>\n\n{% if not me %}\n  <div class="card" style="text-align: center; padding: 40px 20px;">\n    {{ icon(\'user\', 36) }}\n    <h3 style="margin: 12px 0 6px;">Sign in to view your tickets</h3>\n    <p class="text-muted" style="margin-bottom: 18px;">Please login or register to see your bookings, e-tickets, and live updates.</p>\n    <a class="btn" href="/login">{{ icon(\'login\', 16) }} Login to Your Account</a>\n  </div>\n{% else %}\n  <div class="table-wrap" style="margin-bottom: 28px;">\n    <table>\n      <thead>\n        <tr>\n          <th>Booking #</th>\n          <th>Event Title</th>\n          <th>Ticket Type</th>\n          <th>Qty</th>\n          <th>Total</th>\n          <th>Booking Status</th>\n          <th>Payment</th>\n          <th>Actions</th>\n        </tr>\n      </thead>\n      <tbody>\n        {% for r in rows %}\n          <tr>\n            <td><b>#{{ r.booking_id }}</b></td>\n            <td>\n              <a href="/event/{{ r.event_id }}" style="font-weight: 600; color: var(--primary); text-decoration: none;">\n                {{ r.title }}\n              </a>\n              <div class="text-muted" style="font-size: 12px;">{{ r.event_date.strftime(\'%d %b %Y\') if r.event_date else \'\' }}</div>\n            </td>\n            <td>{{ r.type_name }}</td>\n            <td>{{ r.quantity }}</td>\n            <td style="font-weight: 700;">Rs. {{ r.total_amount }}</td>\n            <td>\n              <span class="badge {{ r.status }}">{{ r.status }}</span>\n            </td>\n            <td>\n              <span class="badge {{ r.payment_status }}">\n                {{ r.method }} &middot; {{ r.payment_status }}\n              </span>\n            </td>\n            <td>\n              <div style="display: flex; gap: 6px; align-items: center;">\n                {% if r.status == \'confirmed\' %}\n                  {% if r.payment_status == \'success\' %}\n                    <a class="btn btn-sm" href="/ticket/{{ r.booking_id }}">\n                      {{ icon(\'ticket\', 13) }} E-Ticket\n                    </a>\n                  {% elif r.payment_status == \'pending\' %}\n                    <a class="btn btn-sm" href="/pay/{{ r.booking_id }}">\n                      {{ icon(\'credit-card\', 13) }} Pay Now\n                    </a>\n                  {% endif %}\n                  \n                  <form method="post" action="/cancel/{{ r.booking_id }}" onsubmit="return confirm(\'Cancel this booking and release seats?\');">\n                    <button class="btn btn-danger btn-sm" type="submit">\n                      {{ icon(\'x-circle\', 13) }} Cancel\n                    </button>\n                  </form>\n                {% else %}\n                  <span class="text-muted" style="font-size: 13px;">Cancelled</span>\n                {% endif %}\n              </div>\n            </td>\n          </tr>\n        {% else %}\n          <tr>\n            <td colspan="8" style="text-align: center; padding: 32px; color: var(--text-muted);">\n              You have not made any bookings yet. Browse events and reserve your first ticket!\n            </td>\n          </tr>\n        {% endfor %}\n      </tbody>\n    </table>\n  </div>\n\n  <div class="card">\n    <h2 style="font-size: 18px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n      {{ icon(\'bell\', 18) }} <span>Notifications (MongoDB Feed)</span>\n    </h2>\n\n    <div style="display: flex; flex-direction: column; gap: 10px;">\n      {% for n in notes %}\n        <div style="display: flex; align-items: center; justify-content: space-between; padding: 10px 14px; background: #f8fafc; border-radius: var(--radius-sm); border: 1px solid var(--border);">\n          <div style="display: flex; align-items: center; gap: 10px;">\n            {{ icon(\'check-circle\', 16) }}\n            <span style="font-size: 14px;">{{ n.message }}</span>\n          </div>\n          <span class="text-muted" style="font-size: 12px;">\n            {{ n.created_at.strftime(\'%d %b, %I:%M %p\') if n.created_at else \'\' }}\n          </span>\n        </div>\n      {% else %}\n        <p class="text-muted" style="margin: 0; font-size: 13px;">No new alerts at this moment.</p>\n      {% endfor %}\n    </div>\n  </div>\n{% endif %}\n{% endblock %}'

ADMIN = '{% extends "base.html" %}{% block c %}\n<style>\n  .kpi-row {\n    display: grid;\n    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));\n    gap: 16px;\n    margin-bottom: 24px;\n  }\n  .kpi-card {\n    background: #ffffff;\n    border: 1px solid var(--border);\n    border-radius: var(--radius);\n    padding: 20px;\n    box-shadow: var(--shadow-sm);\n    display: flex;\n    align-items: center;\n    gap: 16px;\n  }\n  .kpi-badge {\n    width: 48px;\n    height: 48px;\n    border-radius: 12px;\n    display: flex;\n    align-items: center;\n    justify-content: center;\n    color: #ffffff;\n    flex-shrink: 0;\n  }\n  .kpi-badge.rev { background: linear-gradient(135deg, #10b981, #059669); }\n  .kpi-badge.tkt { background: linear-gradient(135deg, #4f46e5, #7c3aed); }\n  .kpi-badge.ord { background: linear-gradient(135deg, #f59e0b, #d97706); }\n  .kpi-badge.usr { background: linear-gradient(135deg, #ec4899, #db2777); }\n  .kpi-val {\n    font-size: 24px;\n    font-weight: 800;\n    color: var(--text);\n  }\n  .kpi-title {\n    font-size: 12px;\n    font-weight: 600;\n    color: var(--text-muted);\n    text-transform: uppercase;\n    letter-spacing: 0.04em;\n  }\n  .progress-bg {\n    background: #e2e8f0;\n    border-radius: 6px;\n    height: 8px;\n    width: 100%;\n    min-width: 80px;\n    overflow: hidden;\n  }\n  .progress-fill {\n    background: var(--primary-gradient);\n    height: 100%;\n    border-radius: 6px;\n  }\n</style>\n\n<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 12px;">\n  <div>\n    <h1 style="font-size: 26px; font-weight: 800; margin: 0; display: flex; align-items: center; gap: 10px;">\n      {{ icon(\'dashboard\', 26) }}\n      <span>{{ \'System Administrator\' if role == \'admin\' else \'Organizer\' }} Dashboard</span>\n    </h1>\n    <p class="text-muted" style="margin: 4px 0 0; font-size: 14px;">\n      {{ \'System-wide metrics across all organizers, transactions, users, and audit logs.\' if role == \'admin\' else \'Showing performance telemetry and bookings for your assigned events.\' }}\n    </p>\n  </div>\n  <div>\n    <a class="btn btn-sm" href="/manage">{{ icon(\'plus\', 14) }} Create / Manage Events</a>\n  </div>\n</div>\n\n<div class="kpi-row">\n  <div class="kpi-card">\n    <div class="kpi-badge rev">{{ icon(\'rupee\', 24) }}</div>\n    <div>\n      <div class="kpi-title">Total Revenue</div>\n      <div class="kpi-val">Rs. {{ kpi.revenue }}</div>\n    </div>\n  </div>\n  <div class="kpi-card">\n    <div class="kpi-badge tkt">{{ icon(\'ticket\', 24) }}</div>\n    <div>\n      <div class="kpi-title">Tickets Sold</div>\n      <div class="kpi-val">{{ kpi.tickets }}</div>\n    </div>\n  </div>\n  <div class="kpi-card">\n    <div class="kpi-badge ord">{{ icon(\'receipt\', 24) }}</div>\n    <div>\n      <div class="kpi-title">Confirmed Bookings</div>\n      <div class="kpi-val">{{ kpi.bookings }}</div>\n    </div>\n  </div>\n  <div class="kpi-card">\n    <div class="kpi-badge usr">{{ icon(\'users\', 24) }}</div>\n    <div>\n      <div class="kpi-title">Active Customers</div>\n      <div class="kpi-val">{{ kpi.customers }}</div>\n    </div>\n  </div>\n</div>\n\n<div class="two-col" style="margin-bottom: 24px;">\n  <div class="card">\n    <h2 style="font-size: 17px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n      {{ icon(\'activity\', 18) }} <span>Sales &amp; Revenue per Event (MySQL)</span>\n    </h2>\n    <div class="table-wrap">\n      <table>\n        <thead>\n          <tr>\n            <th>Event</th>\n            <th>Status</th>\n            <th>Sold</th>\n            <th>Revenue</th>\n            <th>Share</th>\n            <th>Rating</th>\n          </tr>\n        </thead>\n        <tbody>\n          {% for s in sales %}\n            <tr>\n              <td><b>{{ s.title }}</b></td>\n              <td><span class="badge {{ s.status }}">{{ s.status }}</span></td>\n              <td>{{ s.sold }}</td>\n              <td style="font-weight: 700;">Rs. {{ s.revenue }}</td>\n              <td style="width: 100px;">\n                <div class="progress-bg">\n                  <div class="progress-fill" style="width: {{ (s.revenue|float / mx * 100)|round }}%;"></div>\n                </div>\n              </td>\n              <td>\n                {% set r = ratings.get(s.event_id) %}\n                {% if r %}\n                  <span style="font-weight: 700; font-size: 13px;">{{ icon(\'star\', 13) }} {{ r[0] }}</span>\n                {% else %}\n                  <span class="text-muted">-</span>\n                {% endif %}\n              </td>\n            </tr>\n          {% endfor %}\n        </tbody>\n      </table>\n    </div>\n  </div>\n\n  <div class="card">\n    <h2 style="font-size: 17px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n      {{ icon(\'credit-card\', 18) }} <span>Payments by Method</span>\n    </h2>\n    <div class="table-wrap">\n      <table>\n        <thead>\n          <tr><th>Method</th><th>Transactions</th><th>Total</th></tr>\n        </thead>\n        <tbody>\n          {% for m in methods %}\n            <tr>\n              <td><b>{{ m.method }}</b></td>\n              <td>{{ m.n }}</td>\n              <td style="font-weight: 700; color: var(--success-text);">Rs. {{ m.total }}</td>\n            </tr>\n          {% else %}\n            <tr><td colspan="3" class="text-muted">No payments recorded.</td></tr>\n          {% endfor %}\n        </tbody>\n      </table>\n    </div>\n  </div>\n</div>\n\n<div class="card" style="margin-bottom: 24px;">\n  <h2 style="font-size: 17px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n    {{ icon(\'receipt\', 18) }} <span>Recent Bookings Telemetry</span>\n  </h2>\n  <div class="table-wrap">\n    <table>\n      <thead>\n        <tr>\n          <th>#</th>\n          <th>Customer</th>\n          <th>Event</th>\n          <th>Ticket Type</th>\n          <th>Qty</th>\n          <th>Amount</th>\n          <th>Payment</th>\n          <th>Status</th>\n          <th>Timestamp</th>\n        </tr>\n      </thead>\n      <tbody>\n        {% for b in recent %}\n          <tr>\n            <td>#{{ b.booking_id }}</td>\n            <td>\n              <b>{{ b.name }}</b>\n              <div class="text-muted" style="font-size: 12px;">{{ b.email }}</div>\n            </td>\n            <td>{{ b.title }}</td>\n            <td>{{ b.type_name }}</td>\n            <td>{{ b.quantity }}</td>\n            <td style="font-weight: 700;">Rs. {{ b.total_amount }}</td>\n            <td><span class="badge {{ b.payment_status }}">{{ b.method }} &middot; {{ b.payment_status }}</span></td>\n            <td><span class="badge {{ b.status }}">{{ b.status }}</span></td>\n            <td class="text-muted" style="font-size: 12px;">\n              {{ b.booking_date.strftime(\'%d %b, %I:%M %p\') if b.booking_date else \'-\' }}\n            </td>\n          </tr>\n        {% else %}\n          <tr><td colspan="9" class="text-muted">No bookings recorded yet.</td></tr>\n        {% endfor %}\n      </tbody>\n    </table>\n  </div>\n</div>\n\n{% if role == \'admin\' %}\n  <div class="two-col" style="margin-bottom: 24px;">\n    <div class="card">\n      <h2 style="font-size: 17px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n        {{ icon(\'calendar\', 18) }} <span>Quick Event Status Override (Admin Only)</span>\n      </h2>\n      <div class="table-wrap">\n        <table>\n          <thead>\n            <tr><th>Event Title</th><th>Change Status</th></tr>\n          </thead>\n          <tbody>\n            {% for s in sales %}\n              <tr>\n                <td><b>{{ s.title }}</b></td>\n                <td>\n                  <form method="post" action="/admin/status/{{ s.event_id }}" style="display: flex; gap: 8px;">\n                    <select name="status" style="padding: 5px 8px; font-size: 13px;">\n                      {% for st in [\'upcoming\', \'ongoing\', \'completed\', \'cancelled\'] %}\n                        <option value="{{ st }}" {{ \'selected\' if st == s.status }}>{{ st }}</option>\n                      {% endfor %}\n                    </select>\n                    <button class="btn btn-secondary btn-sm" type="submit">Save</button>\n                  </form>\n                </td>\n              </tr>\n            {% endfor %}\n          </tbody>\n        </table>\n      </div>\n    </div>\n\n    <div class="card">\n      <h2 style="font-size: 17px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n        {{ icon(\'users\', 18) }} <span>Top Customers (Spenders)</span>\n      </h2>\n      <div class="table-wrap">\n        <table>\n          <thead>\n            <tr><th>Customer</th><th>Orders</th><th>Total Spent</th></tr>\n          </thead>\n          <tbody>\n            {% for t in top %}\n              <tr>\n                <td><b>{{ t.name }}</b></td>\n                <td>{{ t.n }}</td>\n                <td style="font-weight: 700; color: var(--primary);">Rs. {{ t.spent }}</td>\n              </tr>\n            {% else %}\n              <tr><td colspan="3" class="text-muted">No data available.</td></tr>\n            {% endfor %}\n          </tbody>\n        </table>\n      </div>\n    </div>\n  </div>\n\n  <div class="two-col">\n    <div class="card">\n      <h2 style="font-size: 17px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n        {{ icon(\'users\', 18) }} <span>All Registered Users</span>\n      </h2>\n      <div class="table-wrap">\n        <table>\n          <thead>\n            <tr><th>ID</th><th>Name</th><th>Email</th><th>Role</th><th>Bookings</th></tr>\n          </thead>\n          <tbody>\n            {% for u in all_users %}\n              <tr>\n                <td>#{{ u.user_id }}</td>\n                <td><b>{{ u.name }}</b></td>\n                <td class="text-muted" style="font-size: 13px;">{{ u.email }}</td>\n                <td><span class="role-badge role-{{ u.role }}">{{ u.role }}</span></td>\n                <td>{{ u.bookings }}</td>\n              </tr>\n            {% endfor %}\n          </tbody>\n        </table>\n      </div>\n    </div>\n\n    <div class="card">\n      <h2 style="font-size: 17px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n        {{ icon(\'activity\', 18) }} <span>MongoDB Audit Activity Stream</span>\n      </h2>\n      <div style="display: flex; flex-direction: column; gap: 8px;">\n        {% for l in logs %}\n          <div style="padding: 10px 12px; background: #f8fafc; border-radius: var(--radius-sm); border: 1px solid var(--border); font-size: 13px;">\n            <div style="display: flex; justify-content: space-between; margin-bottom: 2px;">\n              <span class="badge" style="background: #e2e8f0; font-size: 11px;">{{ l.action or \'N/A\' }}</span>\n              <span class="text-muted" style="font-size: 11px;">\n                {{ l.timestamp.strftime(\'%d %b, %H:%M\') if l.timestamp else \'-\' }}\n              </span>\n            </div>\n            <div class="text-muted">User ID: {{ l.user_id or \'-\' }}</div>\n          </div>\n        {% else %}\n          <p class="text-muted">No activity logs recorded.</p>\n        {% endfor %}\n      </div>\n    </div>\n  </div>\n{% endif %}\n{% endblock %}'

LOGIN = '{% extends "base.html" %}{% block c %}\n<div class="card" style="max-width: 440px; margin: 30px auto; padding: 32px 28px;">\n  <div style="text-align: center; margin-bottom: 24px;">\n    <div class="brand-logo" style="margin: 0 auto 12px; width: 44px; height: 44px;">\n      {{ icon(\'login\', 22) }}\n    </div>\n    <h1 style="font-size: 24px; font-weight: 800; margin: 0;">Account Login</h1>\n    <p class="text-muted" style="margin: 4px 0 0; font-size: 13px;">Sign in to manage events or access your bookings</p>\n  </div>\n\n  <form method="post" style="display: flex; flex-direction: column; gap: 14px; margin-bottom: 20px;">\n    <div>\n      <label>Email Address</label>\n      <input name="email" type="email" placeholder="e.g. rahul@example.com" required autofocus>\n    </div>\n    <button class="btn" type="submit" style="height: 44px;">\n      {{ icon(\'login\', 16) }} Sign In\n    </button>\n  </form>\n\n  <div style="border-top: 1px solid var(--border); padding-top: 20px;">\n    <div style="font-size: 12px; font-weight: 700; text-transform: uppercase; color: var(--text-muted); margin-bottom: 10px; text-align: center;">\n      1-Click Quick Demo Sign-In\n    </div>\n    <div style="display: flex; flex-direction: column; gap: 8px;">\n      <form method="post">\n        <input type="hidden" name="email" value="rahul@example.com">\n        <button class="btn btn-secondary btn-sm" style="width: 100%; justify-content: space-between;" type="submit">\n          <span><b>Admin:</b> Rahul Sharma</span>\n          <span class="role-badge role-admin">admin</span>\n        </button>\n      </form>\n      <form method="post">\n        <input type="hidden" name="email" value="priya@example.com">\n        <button class="btn btn-secondary btn-sm" style="width: 100%; justify-content: space-between;" type="submit">\n          <span><b>Organizer:</b> Priya Deshmukh</span>\n          <span class="role-badge role-organizer">organizer</span>\n        </button>\n      </form>\n      <form method="post">\n        <input type="hidden" name="email" value="sneha@example.com">\n        <button class="btn btn-secondary btn-sm" style="width: 100%; justify-content: space-between;" type="submit">\n          <span><b>Customer:</b> Sneha Patil</span>\n          <span class="role-badge role-customer">customer</span>\n        </button>\n      </form>\n    </div>\n  </div>\n\n  <p class="text-muted" style="text-align: center; font-size: 13px; margin: 24px 0 0;">\n    Don\'t have an account yet? <a href="/register" style="color: var(--primary); font-weight: 600;">Register here</a>\n  </p>\n</div>\n{% endblock %}'

REGISTER = '{% extends "base.html" %}{% block c %}\n<div class="card" style="max-width: 440px; margin: 30px auto; padding: 32px 28px;">\n  <div style="text-align: center; margin-bottom: 24px;">\n    <div class="brand-logo" style="margin: 0 auto 12px; width: 44px; height: 44px;">\n      {{ icon(\'user-plus\', 22) }}\n    </div>\n    <h1 style="font-size: 24px; font-weight: 800; margin: 0;">Customer Registration</h1>\n    <p class="text-muted" style="margin: 4px 0 0; font-size: 13px;">Create an account to book events and get digital passes</p>\n  </div>\n\n  <form method="post" style="display: flex; flex-direction: column; gap: 14px;">\n    <div>\n      <label>Full Name</label>\n      <input name="name" placeholder="e.g. Tushar Kulkarni" required autofocus>\n    </div>\n    <div>\n      <label>Email Address</label>\n      <input name="email" type="email" placeholder="e.g. tushar@example.com" required>\n    </div>\n    <div>\n      <label>Phone Number (Optional)</label>\n      <input name="phone" placeholder="e.g. +91 98765 43210">\n    </div>\n    <button class="btn" type="submit" style="height: 44px; margin-top: 8px;">\n      {{ icon(\'user-plus\', 16) }} Create Customer Account\n    </button>\n  </form>\n\n  <p class="text-muted" style="text-align: center; font-size: 13px; margin: 24px 0 0;">\n    Already registered? <a href="/login" style="color: var(--primary); font-weight: 600;">Sign in here</a>\n  </p>\n</div>\n{% endblock %}'

PAY = '{% extends "base.html" %}{% block c %}\n<div class="card" style="max-width: 500px; margin: 20px auto; text-align: center; padding: 36px 28px;">\n  <span class="badge confirmed" style="margin-bottom: 12px;">\n    {{ icon(\'clock\', 13) }} Order Reserved\n  </span>\n  \n  <h1 style="font-size: 26px; font-weight: 800; margin: 4px 0 8px;">Complete Payment</h1>\n  <p class="text-muted" style="font-size: 14px; margin: 0 0 16px;">\n    Booking #{{ b.booking_id }} &middot; {{ b.title }} &middot; {{ b.type_name }} x {{ b.quantity }}\n  </p>\n\n  <div style="background: #f8fafc; border: 1px solid var(--border); border-radius: var(--radius); padding: 18px; margin-bottom: 20px;">\n    <div style="font-size: 13px; color: var(--text-muted);">Amount Payable</div>\n    <div style="font-size: 36px; font-weight: 800; color: var(--primary);">Rs. {{ b.total_amount }}</div>\n  </div>\n\n  {% if b.method == \'UPI\' %}\n    <div style="margin-bottom: 20px;">\n      <img src="{{ qr }}" alt="UPI QR Code" style="width: 200px; height: 200px; border: 1px solid var(--border); border-radius: 12px; padding: 8px; background: #ffffff;">\n      <p class="text-muted" style="font-size: 13px; margin: 8px 0 0;">Scan with Google Pay, PhonePe, Paytm or any UPI app</p>\n    </div>\n  {% else %}\n    <div style="background: #eff6ff; border: 1px solid #bfdbfe; color: #1e40af; border-radius: var(--radius-sm); padding: 14px; margin-bottom: 20px; font-size: 14px;">\n      {{ icon(\'credit-card\', 16) }} Simulating checkout via <b>{{ b.method }}</b> gateway.\n    </div>\n  {% endif %}\n\n  <div style="font-size: 13px; color: var(--warning-text); background: var(--warning-bg); border: 1px solid #fde68a; padding: 8px 12px; border-radius: var(--radius-sm); margin-bottom: 20px;">\n    Seats held for: <b id="timer">10:00</b>\n  </div>\n\n  <form method="post" style="margin-bottom: 12px;">\n    <button class="btn" style="width: 100%; height: 46px; font-size: 15px;" type="submit">\n      {{ icon(\'check-circle\', 16) }} {{ \'I Have Paid via UPI\' if b.method == \'UPI\' else \'Simulate Successful Payment\' }}\n    </button>\n  </form>\n\n  <form method="post" action="/cancel/{{ b.booking_id }}">\n    <button class="btn btn-secondary btn-sm" style="width: 100%;" type="submit">\n      Cancel &amp; Release Seats\n    </button>\n  </form>\n</div>\n\n<script>\nlet totalSec = 600;\nsetInterval(() => {\n  if (totalSec > 0) totalSec--;\n  const m = Math.floor(totalSec / 60);\n  const s = String(totalSec % 60).padStart(2, \'0\');\n  const el = document.getElementById(\'timer\');\n  if (el) el.textContent = `${m}:${s}`;\n}, 1000);\n</script>\n{% endblock %}'

TICKET = '{% extends "base.html" %}{% block c %}\n<style>\n  .ticket-card {\n    max-width: 620px;\n    margin: 20px auto;\n    background: #ffffff;\n    border: 1px solid var(--border);\n    border-radius: var(--radius);\n    overflow: hidden;\n    box-shadow: var(--shadow-lg);\n  }\n  .ticket-header {\n    background: var(--primary-gradient);\n    color: #ffffff;\n    padding: 28px;\n    position: relative;\n  }\n  .ticket-tag {\n    font-size: 11px;\n    letter-spacing: 0.1em;\n    font-weight: 800;\n    opacity: 0.85;\n    text-transform: uppercase;\n  }\n  .ticket-title {\n    font-size: 24px;\n    font-weight: 800;\n    margin: 6px 0;\n  }\n  .ticket-meta {\n    font-size: 13px;\n    opacity: 0.9;\n  }\n  .ticket-body {\n    padding: 28px;\n    display: flex;\n    gap: 24px;\n    align-items: center;\n    flex-wrap: wrap;\n  }\n  .ticket-qr {\n    width: 180px;\n    height: 180px;\n    border: 1px solid var(--border);\n    border-radius: 12px;\n    padding: 6px;\n    background: #ffffff;\n  }\n  .ticket-info {\n    flex: 1;\n    min-width: 200px;\n  }\n  .info-group {\n    margin-bottom: 12px;\n  }\n  .info-group label {\n    font-size: 11px;\n    text-transform: uppercase;\n    font-weight: 700;\n    color: var(--text-muted);\n    margin: 0;\n  }\n  .info-group b {\n    font-size: 15px;\n    color: var(--text);\n  }\n  @media print {\n    header, footer, .no-print { display: none !important; }\n    body { background: #ffffff; }\n    .ticket-card { box-shadow: none; border: 1px solid #000; }\n  }\n</style>\n\n<div class="ticket-card">\n  <div class="ticket-header">\n    <div class="ticket-tag">Official E-Ticket &middot; EventHub</div>\n    <div class="ticket-title">{{ b.title }}</div>\n    <div class="ticket-meta">\n      {{ icon(\'clock\', 14) }} {{ b.event_date.strftime(\'%d %b %Y, %I:%M %p\') }} &middot;\n      {{ icon(\'map-pin\', 14) }} {{ b.venue_name }}, {{ b.city }}\n    </div>\n  </div>\n\n  <div class="ticket-body">\n    <img class="ticket-qr" src="{{ qr }}" alt="Ticket QR">\n    \n    <div class="ticket-info">\n      <div class="info-group">\n        <label>Ticket Holder</label>\n        <b>{{ b.name }}</b>\n      </div>\n      \n      <div class="info-group">\n        <label>Pass Tier</label>\n        <b>{{ b.type_name }} &times; {{ b.quantity }}</b>\n      </div>\n\n      <div class="info-group">\n        <label>Ticket Authentication Code</label>\n        <b style="font-family: monospace; font-size: 16px; color: var(--primary);">{{ b.ticket_code }}</b>\n      </div>\n\n      <div>\n        {% if b.checked_in %}\n          <span class="badge refunded">{{ icon(\'check-circle\', 12) }} Checked In (Used)</span>\n        {% else %}\n          <span class="badge confirmed">{{ icon(\'check-circle\', 12) }} Valid for Admission</span>\n        {% endif %}\n      </div>\n    </div>\n  </div>\n</div>\n\n<div class="no-print" style="text-align: center; margin-top: 20px; display: flex; justify-content: center; gap: 10px;">\n  <button class="btn" onclick="window.print()">\n    {{ icon(\'printer\', 16) }} Print or Save as PDF\n  </button>\n  <a class="btn btn-secondary" href="/bookings">\n    My Bookings List\n  </a>\n</div>\n{% endblock %}'

CHECKIN = '{% extends "base.html" %}{% block c %}\n<div style="margin-bottom: 20px;">\n  <h1 style="font-size: 26px; font-weight: 800; margin: 0; display: flex; align-items: center; gap: 10px;">\n    {{ icon(\'checkin\', 26) }} <span>Ticket Check-In &amp; Entry Scanner</span>\n  </h1>\n  <p class="text-muted" style="margin: 4px 0 0;">Validate attendee e-tickets at the entrance. Enter ticket code or scan QR code.</p>\n</div>\n\n<div class="two-col">\n  <div class="card">\n    <h2 style="font-size: 18px; font-weight: 700; margin-bottom: 14px;">Validate Ticket</h2>\n    \n    <form method="post" style="display: flex; flex-direction: column; gap: 14px;">\n      <div>\n        <label>Enter Ticket Code</label>\n        <input name="code" placeholder="e.g. EVT-00001-ABCD" required autofocus style="font-family: monospace; font-size: 16px; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase;">\n      </div>\n      <button class="btn" type="submit" style="height: 44px;">\n        {{ icon(\'checkin\', 18) }} Verify &amp; Check In Attendee\n      </button>\n    </form>\n\n    {% if result %}\n      <div style="margin-top: 20px;" class="msg {{ result[0] }}">\n        {% if result[0] == \'ok\' %}\n          {{ icon(\'check-circle\', 22) }}\n        {% else %}\n          {{ icon(\'x-circle\', 22) }}\n        {% endif %}\n        <div>\n          <b style="font-size: 15px; display: block;">{{ result[1] }}</b>\n          {% if result[2] %}\n            <div style="font-size: 13px; margin-top: 4px;">\n              <b>{{ result[2].name }}</b> &middot; {{ result[2].title }} &middot; {{ result[2].type_name }} (Qty: {{ result[2].quantity }})\n            </div>\n          {% endif %}\n        </div>\n      </div>\n    {% endif %}\n  </div>\n\n  <div class="card">\n    <h2 style="font-size: 18px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n      {{ icon(\'clock\', 18) }} <span>Recent Entry Check-Ins</span>\n    </h2>\n\n    <div style="display: flex; flex-direction: column; gap: 10px;">\n      {% for r in recent %}\n        <div style="padding: 12px 14px; background: #f8fafc; border-radius: var(--radius-sm); border: 1px solid var(--border);">\n          <div style="display: flex; justify-content: space-between; align-items: center;">\n            <b style="font-size: 14px;">{{ r.name }}</b>\n            <span class="badge confirmed" style="font-size: 11px;">Checked In</span>\n          </div>\n          <div class="text-muted" style="font-size: 13px; margin: 2px 0;">{{ r.title }}</div>\n          <div style="font-size: 11px; font-family: monospace; color: var(--text-muted);">\n            {{ r.ticket_code }} &middot; {{ r.checked_in_at.strftime(\'%d %b, %I:%M %p\') }}\n          </div>\n        </div>\n      {% else %}\n        <p class="text-muted">No attendees checked in yet today.</p>\n      {% endfor %}\n    </div>\n  </div>\n</div>\n{% endblock %}'

MANAGE = '{% extends "base.html" %}{% block c %}\n<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 10px;">\n  <h1 style="font-size: 26px; font-weight: 800; margin: 0; display: flex; align-items: center; gap: 10px;">\n    {{ icon(\'calendar\', 26) }} <span>{{ \'All Events Management (Admin)\' if role == \'admin\' else \'My Managed Events\' }}</span>\n  </h1>\n</div>\n\n<details class="card" style="margin-bottom: 24px; cursor: pointer;">\n  <summary style="font-size: 16px; font-weight: 700; display: flex; align-items: center; gap: 8px; color: var(--primary);">\n    {{ icon(\'plus\', 18) }} <span>Create a New Event (Add to MySQL &amp; MongoDB)</span>\n  </summary>\n  \n  <form method="post" action="/manage/create" style="margin-top: 20px; display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px;">\n    <div>\n      <label>Event Title</label>\n      <input name="title" placeholder="e.g. AI Innovation Summit 2026" required>\n    </div>\n    \n    <div>\n      <label>Category</label>\n      <input name="category" list="cat-list" placeholder="Select or type category" required>\n      <datalist id="cat-list">\n        <option>Technology</option>\n        <option>Music</option>\n        <option>Business</option>\n        <option>Festival</option>\n        <option>Comedy</option>\n        <option>Sports</option>\n      </datalist>\n    </div>\n\n    <div>\n      <label>Date and Time</label>\n      <input name="event_date" type="datetime-local" required>\n    </div>\n\n    <div>\n      <label>Venue Location</label>\n      <select name="venue_id" required>\n        {% for v in venues %}\n          <option value="{{ v.venue_id }}">{{ v.venue_name }}, {{ v.city }}</option>\n        {% endfor %}\n      </select>\n    </div>\n\n    <div style="grid-column: 1 / -1;">\n      <label>Search Tags (comma-separated, stored in MongoDB)</label>\n      <input name="tags" placeholder="e.g. artificial intelligence, cloud, machine learning">\n    </div>\n\n    <div style="grid-column: 1 / -1;">\n      <label>Event Description</label>\n      <textarea name="description" rows="3" placeholder="Full details, agenda, and expectations..." required></textarea>\n    </div>\n\n    <div style="border-top: 1px solid var(--border); padding-top: 14px; grid-column: 1 / -1; display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px;">\n      <div>\n        <label>Primary Ticket Name</label>\n        <input name="tname1" placeholder="e.g. General Admission" required>\n      </div>\n      <div>\n        <label>Price (Rs.)</label>\n        <input name="tprice1" type="number" step="0.01" placeholder="999" required>\n      </div>\n      <div>\n        <label>Total Available Seats</label>\n        <input name="tqty1" type="number" placeholder="100" required>\n      </div>\n    </div>\n\n    <div style="grid-column: 1 / -1; display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px;">\n      <div>\n        <label>Secondary Ticket Name (Optional)</label>\n        <input name="tname2" placeholder="e.g. VIP Access">\n      </div>\n      <div>\n        <label>VIP Price (Rs.)</label>\n        <input name="tprice2" type="number" step="0.01" placeholder="2499">\n      </div>\n      <div>\n        <label>VIP Quantity</label>\n        <input name="tqty2" type="number" placeholder="25">\n      </div>\n    </div>\n\n    <div style="grid-column: 1 / -1; margin-top: 10px;">\n      <button class="btn" type="submit" style="height: 44px; width: 100%;">\n        {{ icon(\'plus\', 16) }} Publish Event Now\n      </button>\n    </div>\n  </form>\n</details>\n\n<div class="card">\n  <div class="table-wrap">\n    <table>\n      <thead>\n        <tr>\n          <th>Event Title</th>\n          {% if role == \'admin\' %}<th>Organizer</th>{% endif %}\n          <th>Date</th>\n          <th>Venue</th>\n          <th>Seats Available</th>\n          <th>Status</th>\n          <th>Actions</th>\n        </tr>\n      </thead>\n      <tbody>\n        {% for e in events %}\n          <tr>\n            <td>\n              <b>{{ e.title }}</b>\n              <div class="text-muted" style="font-size: 12px;">{{ e.category }}</div>\n            </td>\n            {% if role == \'admin\' %}\n              <td><b>{{ e.organizer }}</b></td>\n            {% endif %}\n            <td>{{ e.event_date.strftime(\'%d %b %Y\') }}</td>\n            <td>{{ e.venue_name }}</td>\n            <td>\n              <span class="badge {{ \'confirmed\' if e.avail > 0 else \'cancelled\' }}">\n                {{ e.avail }} / {{ e.total }}\n              </span>\n            </td>\n            <td>\n              <form method="post" action="/admin/status/{{ e.event_id }}" style="display: flex; gap: 6px;">\n                <select name="status" style="padding: 4px 8px; font-size: 13px;">\n                  {% for st in [\'upcoming\', \'ongoing\', \'completed\', \'cancelled\'] %}\n                    <option value="{{ st }}" {{ \'selected\' if st == e.status }}>{{ st }}</option>\n                  {% endfor %}\n                </select>\n                <button class="btn btn-secondary btn-sm" type="submit">Save</button>\n              </form>\n            </td>\n            <td style="white-space: nowrap;">\n              <a class="btn btn-secondary btn-sm" href="/event/{{ e.event_id }}">{{ icon(\'eye\', 13) }} View</a>\n              <a class="btn btn-sm" href="/event/{{ e.event_id }}/attendees">{{ icon(\'users\', 13) }} Attendees</a>\n            </td>\n          </tr>\n        {% else %}\n          <tr>\n            <td colspan="7" class="text-muted" style="text-align: center; padding: 30px;">\n              No events found. Click "Create a New Event" above to add your first one.\n            </td>\n          </tr>\n        {% endfor %}\n      </tbody>\n    </table>\n  </div>\n</div>\n{% endblock %}'

ATT = '{% extends "base.html" %}{% block c %}\n<div style="margin-bottom: 20px;">\n  <a class="btn btn-secondary btn-sm" href="/manage">&larr; Back to Events</a>\n  <h1 style="font-size: 26px; font-weight: 800; margin: 12px 0 4px; display: flex; align-items: center; gap: 10px;">\n    {{ icon(\'users\', 26) }} <span>Attendee Roster: {{ ev.title }}</span>\n  </h1>\n  <p class="text-muted" style="margin: 0;">Verified ticket bookings and entry check-in status.</p>\n</div>\n\n<div class="card">\n  <div class="table-wrap">\n    <table>\n      <thead>\n        <tr>\n          <th>Booking #</th>\n          <th>Customer Name</th>\n          <th>Email</th>\n          <th>Ticket Type</th>\n          <th>Qty</th>\n          <th>Total Amount</th>\n          <th>Payment</th>\n          <th>Status</th>\n          <th>Ticket Code</th>\n          <th>Checked In</th>\n        </tr>\n      </thead>\n      <tbody>\n        {% for r in rows %}\n          <tr>\n            <td>#{{ r.booking_id }}</td>\n            <td><b>{{ r.name }}</b></td>\n            <td class="text-muted">{{ r.email }}</td>\n            <td>{{ r.type_name }}</td>\n            <td>{{ r.quantity }}</td>\n            <td style="font-weight: 700;">Rs. {{ r.total_amount }}</td>\n            <td><span class="badge {{ r.payment_status }}">{{ r.payment_status }}</span></td>\n            <td><span class="badge {{ r.status }}">{{ r.status }}</span></td>\n            <td style="font-family: monospace; font-weight: 600;">{{ r.ticket_code or \'-\' }}</td>\n            <td>\n              {% if r.checked_in %}\n                <span class="badge confirmed">{{ icon(\'check-circle\', 12) }} Yes</span>\n              {% else %}\n                <span class="badge" style="background: #f1f5f9; color: #64748b;">No</span>\n              {% endif %}\n            </td>\n          </tr>\n        {% else %}\n          <tr>\n            <td colspan="10" class="text-muted" style="text-align: center; padding: 30px;">\n              No bookings recorded for this event yet.\n            </td>\n          </tr>\n        {% endfor %}\n      </tbody>\n    </table>\n  </div>\n</div>\n{% endblock %}'

USERS = '{% extends "base.html" %}{% block c %}\n<div style="margin-bottom: 20px;">\n  <h1 style="font-size: 26px; font-weight: 800; margin: 0; display: flex; align-items: center; gap: 10px;">\n    {{ icon(\'users\', 26) }} <span>User Roles &amp; Venue Management</span>\n  </h1>\n  <p class="text-muted" style="margin: 4px 0 0;">System administrator console for role elevation and venue registration.</p>\n</div>\n\n<div class="two-col">\n  <div class="card">\n    <h2 style="font-size: 18px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n      {{ icon(\'user\', 18) }} <span>System Users &amp; Permissions</span>\n    </h2>\n    <div class="table-wrap">\n      <table>\n        <thead>\n          <tr><th>ID</th><th>User</th><th>Bookings</th><th>Role Assignment</th></tr>\n        </thead>\n        <tbody>\n          {% for u in people %}\n            <tr>\n              <td>#{{ u.user_id }}</td>\n              <td>\n                <b>{{ u.name }}</b>\n                <div class="text-muted" style="font-size: 12px;">{{ u.email }}</div>\n              </td>\n              <td>{{ u.bookings }}</td>\n              <td>\n                <form method="post" action="/admin/role/{{ u.user_id }}" style="display: flex; gap: 6px;">\n                  <select name="role" style="padding: 4px 8px; font-size: 13px;">\n                    {% for ro in [\'customer\', \'organizer\', \'admin\'] %}\n                      <option value="{{ ro }}" {{ \'selected\' if ro == u.role }}>{{ ro|capitalize }}</option>\n                    {% endfor %}\n                  </select>\n                  <button class="btn btn-secondary btn-sm" type="submit">Update</button>\n                </form>\n              </td>\n            </tr>\n          {% endfor %}\n        </tbody>\n      </table>\n    </div>\n  </div>\n\n  <div>\n    <div class="card" style="margin-bottom: 20px;">\n      <h2 style="font-size: 18px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n        {{ icon(\'building\', 18) }} <span>Add Partner Venue</span>\n      </h2>\n      <form method="post" action="/admin/venue" style="display: flex; flex-direction: column; gap: 12px;">\n        <div>\n          <label>Venue Name</label>\n          <input name="name" placeholder="e.g. Jio World Convention Centre" required>\n        </div>\n        <div>\n          <label>City</label>\n          <input name="city" placeholder="e.g. Mumbai" required>\n        </div>\n        <div>\n          <label>Seating / Hall Capacity</label>\n          <input name="capacity" type="number" placeholder="5000" required>\n        </div>\n        <button class="btn" type="submit" style="margin-top: 6px;">\n          {{ icon(\'plus\', 16) }} Add Venue to MySQL\n        </button>\n      </form>\n    </div>\n\n    <div class="card">\n      <h2 style="font-size: 18px; font-weight: 700; margin-bottom: 14px; display: flex; align-items: center; gap: 8px;">\n        {{ icon(\'building\', 18) }} <span>Existing Registered Venues</span>\n      </h2>\n      <div style="display: flex; flex-direction: column; gap: 8px;">\n        {% for v in venues %}\n          <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 12px; background: #f8fafc; border-radius: var(--radius-sm); border: 1px solid var(--border);">\n            <div>\n              <b style="font-size: 14px;">{{ v.venue_name }}</b>\n              <div class="text-muted" style="font-size: 12px;">{{ v.city }}</div>\n            </div>\n            <span class="badge" style="background: #e2e8f0; font-size: 12px;">Cap: {{ v.capacity }}</span>\n          </div>\n        {% endfor %}\n      </div>\n    </div>\n  </div>\n</div>\n{% endblock %}'

_templates_dict = {
    "manage.html": MANAGE, "attendees.html": ATT, "users.html": USERS, "pay.html": PAY,
    "ticket.html": TICKET, "checkin.html": CHECKIN, "login.html": LOGIN, "register.html": REGISTER,
    "base.html": BASE, "index.html": INDEX, "event.html": EVENT, "bookings.html": BOOKINGS, "admin.html": ADMIN
}

_templates_folder = os.path.join(os.path.dirname(__file__), "templates")
app.jinja_loader = ChoiceLoader([FileSystemLoader(_templates_folder), DictLoader(_templates_dict)])

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Open http://127.0.0.1:{port} in your browser")
    app.run(host="0.0.0.0", port=port, debug=not os.environ.get("PORT"))
