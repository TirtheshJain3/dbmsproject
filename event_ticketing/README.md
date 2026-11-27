# EventHub - Event Management and Ticketing System (MySQL + MongoDB)

Web app: browse events, book/cancel tickets, post reviews, view a dashboard.

| Part | Database | What is used |
|---|---|---|
| users, venues, events, ticket_types, bookings, payments | MySQL | constraints, joins, aggregates, view, index, trigger, stored procedure with transaction |
| event details (tags, schedule), reviews, activity logs | MongoDB | CRUD, $push, $group/$avg, $lookup, indexes |

## Run option A: Docker (easiest)
    docker compose up -d          # starts MySQL (loads db/schema.sql) and MongoDB
    pip install -r requirements.txt
    python app.py                 # wait ~25 s after compose up the first time
Open http://localhost:5000

## Run option B: local installs
1. Install MySQL Server and MongoDB Community Server (both running).
2. Load the schema:  `mysql -u root -p < db/schema.sql`
3. Set your MySQL password (default in code is root123):
   - Windows:  `set MYSQL_PASSWORD=yourpassword`
   - Mac/Linux: `export MYSQL_PASSWORD=yourpassword`
4. `pip install -r requirements.txt` then `python app.py`
Open http://localhost:5000  (MongoDB data is seeded automatically on first start.)

## Demo script
1. Events tab: show cards (MySQL prices/seats + MongoDB tags/schedule/ratings).
2. Book tickets, then try a huge quantity -> "not enough seats" (transaction rollback).
3. My Bookings: cancel one -> seats return (trigger). Check Events tab again.
4. Post a review -> stored in MongoDB, average rating updates.
5. Dashboard: revenue and category sales (MySQL aggregates), top rated and activity (MongoDB).
6. Show db/demo_queries.sql in Workbench and db/mongo_demo.js in mongosh:
   `mysql -u root -p < db/demo_queries.sql`   and   `mongosh < db/mongo_demo.js`

## Files
- app.py - Flask backend (connects to both databases)
- templates/index.html - front end
- db/schema.sql - tables, data, index, view, trigger, procedure
- db/demo_queries.sql - joins, aggregates, transaction, trigger, EXPLAIN
- db/mongo_demo.js - MongoDB CRUD, aggregation, indexes
