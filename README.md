# EventHub - Event Management & Ticketing System (MySQL + MongoDB)

A modern, full-stack DBMS application featuring relational ACID transactions, stored procedures, triggers, views, and MongoDB unstructured document storage, activity auditing, and event reviews.

---

## Architecture Overview

| Part | Database | DBMS Features Used |
|---|---|---|
| **Users, Venues, Events, Ticket Types, Bookings, Payments** | **MySQL** | Foreign key constraints, complex multi-table JOINs, aggregations, database views, B-Tree indexes, stored procedures with transactions & rollback (`book_ticket`), automated inventory triggers |
| **Event Metadata (tags, schedule, speakers), Attendee Reviews, Activity Audit Logs, Notifications** | **MongoDB** | Schema-less documents, nested sub-arrays, `$push`, `$group` / `$avg` aggregation pipelines, real-time activity auditing, and notification streams |

---

## Deploying to Vercel

This repository is pre-configured for seamless deployment to **Vercel** via Serverless Python:

### Step 1: Push to GitHub & Connect to Vercel
1. Push this repository to GitHub.
2. Go to [Vercel Dashboard](https://vercel.com/dashboard) and click **"Add New Project"**.
3. Import your GitHub repository: `https://github.com/TirtheshJain3/dbmsproject`.

### Step 2: Configure Environment Variables in Vercel
In the Vercel Project Settings > **Environment Variables**, add:

| Variable | Description | Example / Recommended Service |
|---|---|---|
| `MYSQL_HOST` | Remote MySQL hostname | Cloud provider (Aiven, TiDB Cloud, Railway, Supabase) |
| `MYSQL_PORT` | MySQL port (default 3306) | `3306` |
| `MYSQL_USER` | MySQL database user | `root` or cloud user |
| `MYSQL_PASSWORD` | MySQL database password | `your-password` |
| `MYSQL_DATABASE` | Database name | `event_ticketing` |
| `MONGO_URI` | MongoDB connection URI | `mongodb+srv://user:pass@cluster.mongodb.net/?retryWrites=true&w=majority` (MongoDB Atlas Free Tier) |
| `MONGO_DB` | MongoDB database name | `event_ticketing_nosql` |
| `SECRET_KEY` | Flask secret key | Any random 32-character string |

### Step 3: Seed Cloud Databases
1. Connect to your cloud MySQL instance and run [`db/schema.sql`](file:///db/schema.sql) to initialize tables, views, stored procedures, and triggers.
2. Optional demo queries: [`db/demo_queries.sql`](file:///db/demo_queries.sql) and [`db/mongo_demo.js`](file:///db/mongo_demo.js).

---

## Local Development

### Option A: Local Python & Databases (Recommended)
1. Ensure MySQL and MongoDB services are running locally.
2. Load the MySQL schema:
   ```bash
   mysql -u root -p < event_ticketing/db/schema.sql
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the web application:
   ```bash
   python web_app.py
   # or
   python app.py
   ```
5. Open `http://127.0.0.1:5000` in your web browser.

---

## Demo Credentials (1-Click Login available on `/login`)
- **System Admin**: `rahul@example.com` (Full system access, manage event status, view users, register venues, view MongoDB audit stream)
- **Organizer**: `priya@example.com` (Create & manage events, track ticket sales, validate attendee tickets at check-in)
- **Customer**: `sneha@example.com` (Browse events, reserve seats, pay via UPI QR code, download e-ticket, submit reviews)

---

## File Structure

- `vercel.json` - Vercel serverless build and routing configuration
- `api/index.py` - Vercel serverless Python WSGI entrypoint
- `requirements.txt` - Project dependencies for Vercel and local runs
- `.env.example` - Template for environment variables
- `web_app.py` / `app.py` - Flask web application entrypoints
- `event_ticketing/` - Application core logic, queries, and templates
  - `templates/` - 13 responsive, modern Jinja2 templates (100% SVG icons, 0 emojis)
  - `db/schema.sql` - Complete MySQL relational schema, views, triggers, and stored procedures
  - `db/demo_queries.sql` - Complex DBMS demonstration queries
  - `db/mongo_demo.js` - MongoDB aggregation and CRUD demonstration scripts
  - `test_all_workflows.py` - Automated end-to-end verification suite testing all 3 user roles
