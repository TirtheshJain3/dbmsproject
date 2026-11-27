USE eventdb;

-- =====================================================
-- DEMO QUERIES  (run one by one during the demo)
-- =====================================================

-- A. View of upcoming events
SELECT * FROM upcoming_events;

-- B. JOIN: who booked what
SELECT u.name, e.title, t.type_name, b.quantity, b.status
FROM bookings b
JOIN users u ON b.user_id = u.user_id
JOIN ticket_types t ON b.type_id = t.type_id
JOIN events e ON t.event_id = e.event_id;

-- C. AGGREGATE: revenue per event
SELECT e.title, SUM(p.amount) AS revenue
FROM payments p
JOIN bookings b ON p.booking_id = b.booking_id
JOIN ticket_types t ON b.type_id = t.type_id
JOIN events e ON t.event_id = e.event_id
GROUP BY e.title ORDER BY revenue DESC;

-- D. AGGREGATE: tickets sold per category
SELECT e.category, SUM(b.quantity) AS tickets_sold
FROM bookings b
JOIN ticket_types t ON b.type_id = t.type_id
JOIN events e ON t.event_id = e.event_id
WHERE b.status = 'CONFIRMED'
GROUP BY e.category;

-- E. SUBQUERY: events with revenue above average
SELECT title FROM events WHERE event_id IN (
  SELECT t.event_id FROM payments p
  JOIN bookings b ON p.booking_id=b.booking_id
  JOIN ticket_types t ON b.type_id=t.type_id
  GROUP BY t.event_id
  HAVING SUM(p.amount) > (SELECT AVG(amount) FROM payments));

-- F. TRANSACTION via procedure: success, then failure (too many seats)
CALL sp_book_ticket(2, 2, 2, 'Card');
CALL sp_book_ticket(2, 2, 9999, 'Card');

-- G. MANUAL TRANSACTION: ROLLBACK demo
SELECT available_seats FROM ticket_types WHERE type_id = 1;
START TRANSACTION;
UPDATE ticket_types SET available_seats = available_seats - 5 WHERE type_id = 1;
SELECT available_seats FROM ticket_types WHERE type_id = 1;  -- shows reduced
ROLLBACK;
SELECT available_seats FROM ticket_types WHERE type_id = 1;  -- back to original

-- H. TRIGGER test
SELECT available_seats FROM ticket_types WHERE type_id = 1;
UPDATE bookings SET status = 'CANCELLED' WHERE booking_id = 1;
SELECT available_seats FROM ticket_types WHERE type_id = 1;  -- +2

-- I. INDEX proof
EXPLAIN SELECT * FROM events WHERE event_date > '2026-12-01';
