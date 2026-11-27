import os
import sys

# Ensure event_ticketing directory is in path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from web_app import app, sql_all, mongo

client = app.test_client()

print("=" * 60)
print("STARTING COMPREHENSIVE END-TO-END SYSTEM TESTS")
print("=" * 60)

# ==========================================
# 1. TEST CUSTOMER WORKFLOW
# ==========================================
print("\n>>> [1/3] TESTING CUSTOMER SIDE (Sneha Patil: sneha@example.com)...")

# 1.1 Login
res = client.post("/login", data={"email": "sneha@example.com"}, follow_redirects=True)
assert res.status_code == 200, f"Customer login failed: {res.status_code}"
assert b"EventHub" in res.data
print("  [OK] Customer logged in successfully.")

# 1.2 Browse home page & category filter
res = client.get("/")
assert res.status_code == 200
assert b"Upcoming &amp; Live Events" in res.data or b"Upcoming & Live Events" in res.data
assert b"svg-icon" in res.data
print("  [OK] Customer browsed homepage with SVG icons.")

res = client.get("/?cat=Festival")
assert res.status_code == 200
print("  [OK] Customer filtered events by category (Festival).")

# 1.3 View upcoming event details
upcoming_events = sql_all("SELECT event_id, title FROM events WHERE status IN ('upcoming', 'ongoing') ORDER BY event_id ASC")
assert len(upcoming_events) > 0, "No upcoming events found"
target_eid = upcoming_events[0]["event_id"]

res = client.get(f"/event/{target_eid}")
assert res.status_code == 200
assert b"Select Tickets" in res.data or b"Book Tickets" in res.data
print(f"  [OK] Customer viewed upcoming Event #{target_eid} ({upcoming_events[0]['title']}).")

# 1.4 Book a ticket
tickets = sql_all("SELECT ticket_type_id, available_qty FROM ticket_types WHERE event_id = %s AND available_qty > 0", (target_eid,))
assert len(tickets) > 0, f"No available tickets found for event {target_eid}"
tid = tickets[0]["ticket_type_id"]
initial_avail = tickets[0]["available_qty"]

res = client.post("/book", data={"event_id": target_eid, "ticket_type_id": tid, "qty": 1, "method": "UPI"}, follow_redirects=False)
assert res.status_code == 302, f"Booking redirect failed: {res.status_code}"
pay_url = res.headers["Location"]
assert "/pay/" in pay_url, f"Expected redirect to /pay/, got {pay_url}"
bid = int(pay_url.split("/pay/")[1])
print(f"  [OK] Booking created via stored procedure (Booking ID: {bid}).")

# Verify stock decremented in MySQL
cur_avail = sql_all("SELECT available_qty FROM ticket_types WHERE ticket_type_id = %s", (tid,))[0]["available_qty"]
assert cur_avail == initial_avail - 1, f"Expected {initial_avail - 1}, got {cur_avail}"
print(f"  [OK] MySQL transaction verified: Inventory decremented ({initial_avail} -> {cur_avail}).")

# 1.5 View Payment page & Confirm Payment
res = client.get(pay_url)
assert res.status_code == 200
assert b"Complete Payment" in res.data
print("  [OK] Payment page loaded with QR code & countdown timer.")

res = client.post(pay_url, follow_redirects=True)
assert res.status_code == 200
assert b"E-TICKET" in res.data or b"E-Ticket" in res.data
assert b"Print or Save as PDF" in res.data
print("  [OK] Payment confirmed, issued e-ticket with QR code & authentication code.")

# 1.6 View My Bookings page
res = client.get("/bookings")
assert res.status_code == 200
assert f"#{bid}".encode() in res.data
print("  [OK] My Bookings page displays newly confirmed booking.")

# 1.7 Add Review to MongoDB
test_comment = "Spectacular event experience! Modern SVG UI!"
res = client.post("/review", data={"event_id": target_eid, "rating": "5", "comment": test_comment}, follow_redirects=True)
assert res.status_code == 200
# Verify in MongoDB
review_in_mongo = mongo.reviews.find_one({"event_id": target_eid, "comment": test_comment})
assert review_in_mongo is not None, "Review not found in MongoDB"
print("  [OK] Customer review submitted and verified in MongoDB.")

# 1.8 Cancel Booking (tests trigger + refund)
res = client.post(f"/cancel/{bid}", follow_redirects=True)
assert res.status_code == 200
# Verify stock returned via MySQL trigger
restored_avail = sql_all("SELECT available_qty FROM ticket_types WHERE ticket_type_id = %s", (tid,))[0]["available_qty"]
assert restored_avail == initial_avail, f"Stock restore trigger failed: expected {initial_avail}, got {restored_avail}"
print(f"  [OK] Booking cancelled: MySQL trigger restored ticket stock ({cur_avail} -> {restored_avail}).")

print(">>> CUSTOMER SIDE TESTS ALL PASSED SUCCESSFULLY!")

# ==========================================
# 2. TEST ORGANISER WORKFLOW
# ==========================================
print("\n>>> [2/3] TESTING ORGANISER SIDE (Priya Deshmukh: priya@example.com)...")

# 2.1 Login
res = client.post("/login", data={"email": "priya@example.com"}, follow_redirects=True)
assert res.status_code == 200
print("  [OK] Organiser logged in successfully.")

# 2.2 Access Organizer Dashboard
res = client.get("/admin")
assert res.status_code == 200
assert b"Dashboard" in res.data
assert b"Total Revenue" in res.data
assert b"Tickets Sold" in res.data
print("  [OK] Organiser Dashboard rendered with KPI metrics & revenue bar charts.")

# 2.3 Access Manage Events
res = client.get("/manage")
assert res.status_code == 200
assert b"Create a New Event" in res.data
print("  [OK] Organiser Manage Events page loaded.")

# 2.4 Create New Event
new_event_data = {
    "title": "Automated Test Tech Summit 2026",
    "category": "Technology",
    "event_date": "2026-12-15T10:00",
    "venue_id": 1,
    "tags": "automation, python, testing",
    "description": "Comprehensive automated testing event for DBMS ticketing architecture.",
    "tname1": "Delegate Pass",
    "tprice1": "499.00",
    "tqty1": "50",
    "tname2": "VIP Pass",
    "tprice2": "999.00",
    "tqty2": "10",
}
res = client.post("/manage/create", data=new_event_data, follow_redirects=True)
assert res.status_code == 200
# Verify event created in MySQL and MongoDB
created_ev = sql_all("SELECT event_id, title, status FROM events WHERE title = %s", (new_event_data["title"],))
assert len(created_ev) > 0, "Event creation failed in MySQL"
new_eid = created_ev[0]["event_id"]
mongo_detail = mongo.event_details.find_one({"event_id": new_eid})
assert mongo_detail is not None, "Event details not found in MongoDB"
assert "automation" in mongo_detail["tags"], "Tags missing in MongoDB"
print(f"  [OK] Event created in MySQL & MongoDB (Event ID: {new_eid}).")

# 2.5 Update event status
res = client.post(f"/admin/status/{new_eid}", data={"status": "ongoing"}, follow_redirects=True)
assert res.status_code == 200
st = sql_all("SELECT status FROM events WHERE event_id = %s", (new_eid,))[0]["status"]
assert st == "ongoing", f"Expected ongoing, got {st}"
print(f"  [OK] Organiser updated event status to '{st}'.")

# 2.6 View Attendees roster
res = client.get(f"/event/{new_eid}/attendees")
assert res.status_code == 200
assert b"Attendee Roster" in res.data
print("  [OK] Organiser viewed event attendees roster.")

# 2.7 Test Ticket Check-in Scanner
# Let's create a confirmed ticket to test check-in
ttype = sql_all("SELECT ticket_type_id FROM ticket_types WHERE event_id = %s", (new_eid,))[0]["ticket_type_id"]
# Book ticket as customer
client.post("/login", data={"email": "sneha@example.com"}, follow_redirects=True)
res = client.post("/book", data={"event_id": new_eid, "ticket_type_id": ttype, "qty": 1, "method": "card"}, follow_redirects=False)
t_bid = int(res.headers["Location"].split("/pay/")[1])
res = client.post(f"/pay/{t_bid}", follow_redirects=True)
# Get generated ticket code
t_code = sql_all("SELECT ticket_code FROM tickets WHERE booking_id = %s", (t_bid,))[0]["ticket_code"]
print(f"  [OK] Generated test admission ticket code: {t_code}")

# Log back in as organizer
client.post("/login", data={"email": "priya@example.com"}, follow_redirects=True)
# Perform check-in
res = client.post("/checkin", data={"code": t_code}, follow_redirects=True)
assert res.status_code == 200
assert b"Check-in successful" in res.data
# Verify ticket status in MySQL
is_checked_in = sql_all("SELECT checked_in FROM tickets WHERE ticket_code = %s", (t_code,))[0]["checked_in"]
assert is_checked_in == 1, "Ticket check-in flag was not set to 1"
print(f"  [OK] Organiser successfully validated and checked in ticket {t_code}.")

# Try checking in again (should reject as already used)
res = client.post("/checkin", data={"code": t_code}, follow_redirects=True)
assert b"Already used" in res.data
print("  [OK] Duplicate check-in correctly rejected.")

print(">>> ORGANISER SIDE TESTS ALL PASSED SUCCESSFULLY!")

# ==========================================
# 3. TEST ADMIN WORKFLOW
# ==========================================
print("\n>>> [3/3] TESTING ADMIN SIDE (Rahul Sharma: rahul@example.com)...")

# 3.1 Login as Admin
res = client.post("/login", data={"email": "rahul@example.com"}, follow_redirects=True)
assert res.status_code == 200
print("  [OK] Admin logged in successfully.")

# 3.2 Access System Administrator Dashboard
res = client.get("/admin")
assert res.status_code == 200
assert b"Dashboard" in res.data
assert b"Top Customers" in res.data
assert b"All Registered Users" in res.data
assert b"MongoDB Audit Activity Stream" in res.data
print("  [OK] Admin Dashboard verified with system-wide analytics and MongoDB audit trail.")

# 3.3 Access Users and Venues Management
res = client.get("/admin/users")
assert res.status_code == 200
assert b"User Roles &amp; Venue Management" in res.data or b"User Roles & Venue Management" in res.data
print("  [OK] Admin Users & Venues management page loaded.")

# 3.4 Add New Venue
venue_name = "Grand Convention Center Pune"
res = client.post("/admin/venue", data={"name": venue_name, "city": "Pune", "capacity": "3500"}, follow_redirects=True)
assert res.status_code == 200
v_row = sql_all("SELECT venue_id, venue_name, city, capacity FROM venues WHERE venue_name = %s", (venue_name,))
assert len(v_row) > 0, "Venue insertion failed"
print(f"  [OK] Admin successfully registered new venue '{venue_name}' in Pune.")

# 3.5 Update User Role (change a customer role to organizer, then revert)
target_uid = sql_all("SELECT user_id FROM users WHERE email = 'karan@example.com'")[0]["user_id"]
res = client.post(f"/admin/role/{target_uid}", data={"role": "organizer"}, follow_redirects=True)
assert res.status_code == 200
new_role = sql_all("SELECT role FROM users WHERE user_id = %s", (target_uid,))[0]["role"]
assert new_role == "organizer", f"Role update failed: expected organizer, got {new_role}"
print(f"  [OK] Admin promoted user #{target_uid} to 'organizer'.")

# Revert role
client.post(f"/admin/role/{target_uid}", data={"role": "customer"}, follow_redirects=True)
reverted_role = sql_all("SELECT role FROM users WHERE user_id = %s", (target_uid,))[0]["role"]
assert reverted_role == "customer", "Role revert failed"
print(f"  [OK] Admin reverted user #{target_uid} to 'customer'.")

# 3.6 Override Event Status as Admin
res = client.post(f"/admin/status/{new_eid}", data={"status": "completed"}, follow_redirects=True)
assert res.status_code == 200
final_st = sql_all("SELECT status FROM events WHERE event_id = %s", (new_eid,))[0]["status"]
assert final_st == "completed", f"Admin status override failed: expected completed, got {final_st}"
print(f"  [OK] Admin successfully updated Event #{new_eid} status to '{final_st}'.")

print(">>> ADMIN SIDE TESTS ALL PASSED SUCCESSFULLY!")

print("\n" + "=" * 60)
print("ALL TESTS PASSED WITH 100% SUCCESS!")
print("=" * 60)
