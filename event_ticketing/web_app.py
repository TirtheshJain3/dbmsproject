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
        import re
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        phone_raw = request.form.get("phone", "").strip()
        phone = re.sub(r"\D", "", phone_raw)

        if not name or not email:
            flash("Full name and email are required.", "error")
        elif len(name) < 2 or not re.match(r"^[a-zA-Z\s\.'-]+$", name):
            flash("Please enter a valid full name (letters and spaces only, at least 2 characters).", "error")
        elif "@" not in email or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            flash("Invalid email format. Email must contain '@' and a valid domain (e.g. name@gmail.com).", "error")
        elif len(phone) != 10:
            flash("Mobile number must consist of exactly 10 digits (e.g. 9876543210).", "error")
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
            flash(f"Account created successfully. Welcome to EventHub, {name}!", "ok")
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
_templates_folder = os.path.join(os.path.dirname(__file__), "templates")

def _load_tmpl(name):
    p = os.path.join(_templates_folder, name)
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            return f.read()
    return ""

BASE = _load_tmpl("base.html")
INDEX = _load_tmpl("index.html")
EVENT = _load_tmpl("event.html")
BOOKINGS = _load_tmpl("bookings.html")
ADMIN = _load_tmpl("admin.html")
LOGIN = _load_tmpl("login.html")
REGISTER = _load_tmpl("register.html")
PAY = _load_tmpl("pay.html")
TICKET = _load_tmpl("ticket.html")
CHECKIN = _load_tmpl("checkin.html")
MANAGE = _load_tmpl("manage.html")
ATT = _load_tmpl("attendees.html")
USERS = _load_tmpl("users.html")

_templates_dict = {
    "manage.html": MANAGE, "attendees.html": ATT, "users.html": USERS, "pay.html": PAY,
    "ticket.html": TICKET, "checkin.html": CHECKIN, "login.html": LOGIN, "register.html": REGISTER,
    "base.html": BASE, "index.html": INDEX, "event.html": EVENT, "bookings.html": BOOKINGS, "admin.html": ADMIN
}

app.jinja_loader = ChoiceLoader([FileSystemLoader(_templates_folder), DictLoader(_templates_dict)])

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Open http://127.0.0.1:{port} in your browser")
    app.run(host="0.0.0.0", port=port, debug=not os.environ.get("PORT"))
