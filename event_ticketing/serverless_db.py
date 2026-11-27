import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.environ.get("TEMP", "/tmp"), "event_hub_serverless.db")

def init_serverless_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT,
        role TEXT CHECK(role IN ('customer', 'organizer', 'admin')) DEFAULT 'customer'
    );

    CREATE TABLE IF NOT EXISTS venues (
        venue_id INTEGER PRIMARY KEY AUTOINCREMENT,
        venue_name TEXT NOT NULL,
        city TEXT NOT NULL,
        capacity INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS events (
        event_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        event_date TIMESTAMP NOT NULL,
        venue_id INTEGER NOT NULL REFERENCES venues(venue_id),
        organizer_id INTEGER NOT NULL REFERENCES users(user_id),
        status TEXT CHECK(status IN ('upcoming', 'ongoing', 'completed', 'cancelled')) DEFAULT 'upcoming'
    );

    CREATE TABLE IF NOT EXISTS ticket_types (
        ticket_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_id INTEGER NOT NULL REFERENCES events(event_id),
        type_name TEXT NOT NULL,
        price REAL NOT NULL,
        total_qty INTEGER NOT NULL,
        available_qty INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS bookings (
        booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(user_id),
        ticket_type_id INTEGER NOT NULL REFERENCES ticket_types(ticket_type_id),
        quantity INTEGER NOT NULL,
        total_amount REAL NOT NULL,
        booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT CHECK(status IN ('confirmed', 'cancelled')) DEFAULT 'confirmed'
    );

    CREATE TABLE IF NOT EXISTS payments (
        payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER UNIQUE NOT NULL REFERENCES bookings(booking_id),
        amount REAL NOT NULL,
        payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        method TEXT CHECK(method IN ('card', 'UPI', 'netbanking', 'cash')) NOT NULL,
        payment_status TEXT CHECK(payment_status IN ('success', 'failed', 'pending', 'refunded')) DEFAULT 'pending',
        paid_at TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS tickets (
        ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER UNIQUE NOT NULL REFERENCES bookings(booking_id),
        ticket_code TEXT UNIQUE NOT NULL,
        checked_in INTEGER DEFAULT 0,
        checked_in_at TIMESTAMP
    );
    """)

    # Seed if users table is empty
    cur.execute("SELECT COUNT(*) FROM users")
    if cur.fetchone()[0] == 0:
        cur.executescript("""
        INSERT INTO users (user_id, name, email, phone, role) VALUES
        (1, 'Rahul Sharma', 'rahul@example.com', '9876543210', 'admin'),
        (2, 'Priya Deshmukh', 'priya@example.com', '9876543211', 'organizer'),
        (3, 'Amit Kulkarni', 'amit@example.com', '9876543212', 'organizer'),
        (4, 'Sneha Patil', 'sneha@example.com', '9876543213', 'customer'),
        (5, 'Rohan Joshi', 'rohan@example.com', '9876543214', 'customer'),
        (6, 'Neha Singh', 'neha@example.com', '9876543215', 'customer'),
        (7, 'Karan Mehta', 'karan@example.com', '9876543216', 'customer'),
        (8, 'Anjali Rao', 'anjali@example.com', '9876543217', 'customer'),
        (9, 'Tirthesh Jain', 'tirtheshjain76@gmail.com', '9876543218', 'customer');

        INSERT INTO venues (venue_id, venue_name, city, capacity) VALUES
        (1, 'Jio World Convention Centre', 'Mumbai', 5000),
        (2, 'Balewadi Stadium', 'Pune', 8000),
        (3, 'Chowdiah Memorial Hall', 'Bangalore', 1000),
        (4, 'Indira Gandhi Arena', 'Delhi', 12000),
        (5, 'Phoenix Marketcity Mall', 'Pune', 500);

        INSERT INTO events (event_id, title, category, event_date, venue_id, organizer_id, status) VALUES
        (1, 'Tech Summit 2026', 'Technology', '2026-03-15 09:00:00', 1, 2, 'completed'),
        (2, 'Rock Night Live', 'Music', '2026-03-20 18:30:00', 2, 3, 'completed'),
        (3, 'Startup Pitch Fest', 'Business', '2026-04-05 10:00:00', 3, 2, 'completed'),
        (4, 'Food & Culture Carnival', 'Festival', '2026-04-12 11:00:00', 5, 2, 'upcoming'),
        (5, 'Stand-up Comedy Evening', 'Comedy', '2026-04-18 20:00:00', 3, 3, 'upcoming'),
        (6, 'Marathon for Health', 'Sports', '2026-05-01 06:00:00', 4, 2, 'upcoming');

        INSERT INTO ticket_types (ticket_type_id, event_id, type_name, price, total_qty, available_qty) VALUES
        (1, 1, 'General', 499.00, 500, 480),
        (2, 1, 'VIP', 1499.00, 100, 95),
        (3, 2, 'Early Bird', 299.00, 1000, 950),
        (4, 2, 'Front Row', 899.00, 200, 180),
        (5, 3, 'Visitor', 199.00, 300, 290),
        (6, 3, 'Founder Pass', 999.00, 50, 45),
        (7, 4, 'Entry Pass', 99.00, 2000, 1950),
        (8, 4, 'Food Voucher Combo', 399.00, 500, 480),
        (9, 5, 'Standard', 349.00, 400, 380),
        (10, 5, 'Premium', 699.00, 100, 90),
        (11, 6, '5K Run', 249.00, 1500, 1450),
        (12, 6, '10K Challenge', 499.00, 800, 780);

        INSERT INTO bookings (booking_id, user_id, ticket_type_id, quantity, total_amount, booking_date, status) VALUES
        (1, 4, 1, 2, 998.00, '2026-02-01 10:30:00', 'confirmed'),
        (2, 5, 2, 1, 1499.00, '2026-02-02 14:15:00', 'confirmed'),
        (3, 6, 3, 3, 897.00, '2026-02-05 18:00:00', 'confirmed');

        INSERT INTO payments (payment_id, booking_id, amount, payment_date, method, payment_status, paid_at) VALUES
        (1, 1, 998.00, '2026-02-01 10:31:00', 'UPI', 'success', '2026-02-01 10:31:00'),
        (2, 2, 1499.00, '2026-02-02 14:16:00', 'card', 'success', '2026-02-02 14:16:00'),
        (3, 3, 897.00, '2026-02-05 18:01:00', 'netbanking', 'success', '2026-02-05 18:01:00');

        INSERT INTO tickets (ticket_id, booking_id, ticket_code, checked_in, checked_in_at) VALUES
        (1, 1, 'EVT-00001-A1B2', 1, '2026-03-15 09:15:00'),
        (2, 2, 'EVT-00002-C3D4', 1, '2026-03-15 09:20:00'),
        (3, 3, 'EVT-00003-E5F6', 0, NULL);
        """)
        con.commit()
    con.close()

init_serverless_db()

def serverless_sql_all(q, p=()):
    init_serverless_db()
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    
    # Adapt SQL syntax
    q_sqlite = q.replace('%s', '?').replace('NOW()', "datetime('now')").replace('INSERT IGNORE', 'INSERT OR IGNORE')
    cur.execute(q_sqlite, p)
    rows = [dict(r) for r in cur.fetchall()]
    
    # Convert string dates back to datetime objects for jinja template strftime
    for r in rows:
        for k in ['event_date', 'booking_date', 'payment_date', 'paid_at', 'checked_in_at']:
            if k in r and isinstance(r[k], str):
                try:
                    r[k] = datetime.fromisoformat(r[k].replace(' ', 'T'))
                except Exception:
                    pass
    cur.close()
    con.close()
    return rows

def serverless_sql_exec(q, p=()):
    init_serverless_db()
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    q_sqlite = q.replace('%s', '?').replace('NOW()', "datetime('now')").replace('INSERT IGNORE', 'INSERT OR IGNORE')
    cur.execute(q_sqlite, p)
    con.commit()
    cur.close()
    con.close()

# Mock MongoDB Collections
class MockCollection:
    def __init__(self, data=None):
        self.data = data or []

    def find(self, query=None, projection=None):
        res = list(self.data)
        if query:
            res = [d for d in res if all(d.get(k) == v for k, v in query.items())]
        return MockCursor(res)

    def find_one(self, query=None):
        for d in self.data:
            if all(d.get(k) == v for k, v in (query or {}).items()):
                return d
        return None

    def insert_one(self, doc):
        self.data.insert(0, doc)

    def aggregate(self, pipeline):
        # Handle [{"$group": {"_id": "$event_id", "avg": {"$avg": "$rating"}, "n": {"$sum": 1}}}]
        groups = {}
        for d in self.data:
            eid = d.get("event_id")
            if eid not in groups:
                groups[eid] = []
            groups[eid].append(d.get("rating", 5))
        return [{"_id": eid, "avg": sum(r)/len(r), "n": len(r)} for eid, r in groups.items()]

class MockCursor:
    def __init__(self, data):
        self._data = data

    def sort(self, field, order=-1):
        try:
            self._data.sort(key=lambda x: x.get(field, 0), reverse=(order == -1))
        except Exception:
            pass
        return self

    def limit(self, n):
        self._data = self._data[:n]
        return self

    def __iter__(self):
        return iter(self._data)

    def __getitem__(self, item):
        return self._data[item]

class MockMongo:
    def __init__(self):
        self.event_details = MockCollection([
            {"event_id": 1, "description": "Annual flagship conference on AI, cloud computing, and DevOps.", "tags": ["AI", "Cloud", "Tech"], "speakers": [{"name": "Dr. Ramesh Gupta", "topic": "Generative AI"}, {"name": "Sara Chen", "topic": "Cloud Native Architecture"}], "schedule": [{"time": "09:30 AM", "session": "Opening Keynote"}, {"time": "11:00 AM", "session": "Future of AI in Enterprise"}]},
            {"event_id": 2, "description": "High-energy rock music festival featuring top indie bands across India.", "tags": ["Music", "Rock", "Live Concert"], "speakers": [], "schedule": [{"time": "06:30 PM", "session": "Gates Open"}, {"time": "07:30 PM", "session": "Opening Act"}]},
            {"event_id": 3, "description": "100+ startups pitch to top VCs, angel investors, and ecosystem partners.", "tags": ["Business", "Startups", "Funding"], "speakers": [{"name": "Vijay Shekhar", "topic": "Scaling to 10M Users"}], "schedule": []},
            {"event_id": 4, "description": "Three days of culinary delights, food trucks, masterclasses, and local artisan crafts.", "tags": ["Food", "Festival", "Culture"], "speakers": [], "schedule": []},
            {"event_id": 5, "description": "An evening of non-stop laughter featuring 5 of the finest stand-up comedians.", "tags": ["Comedy", "Standup", "Entertainment"], "speakers": [], "schedule": []},
            {"event_id": 6, "description": "Annual city marathon with 5K, 10K, and Half Marathon runs promoting cardiac health.", "tags": ["Sports", "Fitness", "Marathon"], "speakers": [], "schedule": []}
        ])
        self.reviews = MockCollection([
            {"event_id": 1, "user_id": 4, "rating": 5, "comment": "Brilliant speakers and seamless venue management!", "date": datetime(2026, 3, 16)},
            {"event_id": 1, "user_id": 5, "rating": 4, "comment": "Great content, food arrangements were top notch.", "date": datetime(2026, 3, 16)},
            {"event_id": 2, "user_id": 6, "rating": 5, "comment": "Electrifying atmosphere! Would definitely attend again.", "date": datetime(2026, 3, 21)}
        ])
        self.activity_logs = MockCollection([
            {"user_id": 1, "action": "SYSTEM_STARTUP", "timestamp": datetime.utcnow()},
            {"user_id": 2, "action": "EVENT_CREATED", "event_id": 4, "timestamp": datetime.utcnow()}
        ])
        self.notifications = MockCollection([
            {"user_id": 4, "message": "Your booking #1 is confirmed for Tech Summit 2026", "type": "booking", "read": False, "created_at": datetime.utcnow()}
        ])
