// =====================================================
// Event Management and Ticketing System : MongoDB part
// Run:  mongosh < eventdb_mongo.js      (or paste into mongosh / Compass shell)
// =====================================================
db = db.getSiblingDB("eventdb");
db.events.drop(); db.reviews.drop(); db.activity_logs.drop();

// ---------- 1. CREATE (insert) ----------
db.events.insertMany([
  { event_id: 1, title: "Tech Fest 2026", category: "Technology",
    venue: { name: "Main Auditorium", city: "Pune" },
    tags: ["coding", "AI"],
    schedule: [ { session: "Keynote", time: "10:00" },
                { session: "Hackathon", time: "12:00" } ] },
  { event_id: 2, title: "Rock Night", category: "Music",
    venue: { name: "City Arena", city: "Mumbai" },
    tags: ["live", "band"],
    schedule: [ { session: "Opening Act", time: "19:00" } ] },
  { event_id: 3, title: "Startup Meetup", category: "Business",
    venue: { name: "Main Auditorium", city: "Pune" },
    tags: ["startup", "networking"], schedule: [] },
  { event_id: 4, title: "Food Carnival", category: "Food",
    venue: { name: "Open Grounds", city: "Nashik" },
    tags: ["street food", "family"], schedule: [] }
]);

db.reviews.insertMany([
  { event_id: 1, user_email: "aarav@mail.com", rating: 5, comment: "Great event",     created_at: new Date() },
  { event_id: 1, user_email: "isha@mail.com",  rating: 4, comment: "Well organized",  created_at: new Date() },
  { event_id: 2, user_email: "rohan@mail.com", rating: 3, comment: "Too crowded",     created_at: new Date() },
  { event_id: 3, user_email: "sneha@mail.com", rating: 5, comment: "Useful talks",    created_at: new Date() },
  { event_id: 4, user_email: "kabir@mail.com", rating: 4, comment: "Tasty food",      created_at: new Date() }
]);

db.activity_logs.insertMany([
  { user_email: "aarav@mail.com", action: "BOOKED",    event_id: 1, at: new Date() },
  { user_email: "isha@mail.com",  action: "BOOKED",    event_id: 1, at: new Date() },
  { user_email: "aarav@mail.com", action: "CANCELLED", event_id: 1, at: new Date() }
]);

// ---------- 2. READ ----------
print("--- Technology events");
printjson(db.events.find({ category: "Technology" }).toArray());

print("--- Events in Pune (title only)");
printjson(db.events.find({ "venue.city": "Pune" }, { title: 1, _id: 0 }).toArray());

print("--- Reviews with rating >= 4");
printjson(db.reviews.find({ rating: { $gte: 4 } }).toArray());

print("--- Events tagged AI");
printjson(db.events.find({ tags: "AI" }, { title: 1, _id: 0 }).toArray());

// ---------- 3. UPDATE ----------
db.events.updateOne({ event_id: 1 }, { $set: { category: "Tech & Coding" } });
db.events.updateOne({ event_id: 1 }, { $push: { tags: "workshop" } });
db.events.updateMany({}, { $set: { active: true } });
db.reviews.updateOne({ user_email: "rohan@mail.com" }, { $set: { rating: 4 } });

// ---------- 4. DELETE ----------
db.activity_logs.deleteOne({ action: "CANCELLED" });
db.reviews.deleteMany({ rating: { $lt: 2 } });

// ---------- 5. AGGREGATION ----------
print("--- Average rating per event (top 3)");
printjson(db.reviews.aggregate([
  { $group: { _id: "$event_id", avg_rating: { $avg: "$rating" }, total_reviews: { $sum: 1 } } },
  { $sort: { avg_rating: -1 } },
  { $limit: 3 }
]).toArray());

print("--- Reviews joined with event title ($lookup)");
printjson(db.reviews.aggregate([
  { $lookup: { from: "events", localField: "event_id", foreignField: "event_id", as: "event" } },
  { $unwind: "$event" },
  { $project: { _id: 0, title: "$event.title", rating: 1, comment: 1 } }
]).toArray());

print("--- Events per city");
printjson(db.events.aggregate([
  { $group: { _id: "$venue.city", events: { $sum: 1 } } }
]).toArray());

// ---------- 6. INDEXES ----------
db.events.createIndex({ category: 1 });
db.events.createIndex({ event_id: 1 }, { unique: true });
db.reviews.createIndex({ event_id: 1 });
print("--- Indexes on events");
printjson(db.events.getIndexes());
