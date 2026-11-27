-- =====================================================
-- Event Management and Ticketing System : MySQL part
-- Run:  mysql -u root -p < eventdb_mysql.sql
--  or in Workbench: File > Open SQL Script > Execute all
-- =====================================================
DROP DATABASE IF EXISTS eventdb;
CREATE DATABASE eventdb;
USE eventdb;

-- ---------- 1. TABLES (3NF) ----------
CREATE TABLE users (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) UNIQUE NOT NULL,
  phone VARCHAR(15)
);

CREATE TABLE venues (
  venue_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  city VARCHAR(50),
  capacity INT CHECK (capacity > 0)
);

CREATE TABLE events (
  event_id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(150) NOT NULL,
  category VARCHAR(50),
  event_date DATETIME NOT NULL,
  venue_id INT NOT NULL,
  FOREIGN KEY (venue_id) REFERENCES venues(venue_id)
);

CREATE TABLE ticket_types (
  type_id INT AUTO_INCREMENT PRIMARY KEY,
  event_id INT NOT NULL,
  type_name VARCHAR(30) NOT NULL,
  price DECIMAL(8,2) NOT NULL CHECK (price >= 0),
  total_seats INT NOT NULL,
  available_seats INT NOT NULL CHECK (available_seats >= 0),
  FOREIGN KEY (event_id) REFERENCES events(event_id)
);

CREATE TABLE bookings (
  booking_id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  type_id INT NOT NULL,
  quantity INT NOT NULL CHECK (quantity > 0),
  booking_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  status ENUM('CONFIRMED','CANCELLED') DEFAULT 'CONFIRMED',
  FOREIGN KEY (user_id) REFERENCES users(user_id),
  FOREIGN KEY (type_id) REFERENCES ticket_types(type_id)
);

CREATE TABLE payments (
  payment_id INT AUTO_INCREMENT PRIMARY KEY,
  booking_id INT UNIQUE NOT NULL,
  amount DECIMAL(10,2) NOT NULL,
  method VARCHAR(20),
  paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
);

-- ---------- 2. SAMPLE DATA ----------
INSERT INTO venues (name, city, capacity) VALUES
('Main Auditorium','Pune',500),
('City Arena','Mumbai',2000),
('Open Grounds','Nashik',5000);

INSERT INTO users (name, email, phone) VALUES
('Aarav Shah','aarav@mail.com','9800000001'),
('Isha Patil','isha@mail.com','9800000002'),
('Rohan Mehta','rohan@mail.com','9800000003'),
('Sneha Kulkarni','sneha@mail.com','9800000004'),
('Kabir Singh','kabir@mail.com','9800000005');

INSERT INTO events (title, category, event_date, venue_id) VALUES
('Tech Fest 2026','Technology','2026-12-15 10:00:00',1),
('Rock Night','Music','2026-12-20 19:00:00',2),
('Startup Meetup','Business','2026-12-22 16:00:00',1),
('Food Carnival','Food','2027-01-05 12:00:00',3);

INSERT INTO ticket_types (event_id, type_name, price, total_seats, available_seats) VALUES
(1,'General',300,200,200),
(1,'VIP',800,50,50),
(2,'General',1000,1000,1000),
(2,'VIP',3000,100,100),
(3,'General',200,100,100),
(4,'General',150,500,500);

INSERT INTO bookings (user_id, type_id, quantity) VALUES
(1,1,2),(2,2,1),(3,3,4),(4,5,2),(5,6,3);

UPDATE ticket_types t
JOIN (SELECT type_id, SUM(quantity) q FROM bookings GROUP BY type_id) b
  ON t.type_id = b.type_id
SET t.available_seats = t.available_seats - b.q;

INSERT INTO payments (booking_id, amount, method) VALUES
(1,600,'UPI'),(2,800,'Card'),(3,4000,'UPI'),(4,400,'Cash'),(5,450,'UPI');

-- ---------- 3. INDEX ----------
CREATE INDEX idx_event_date ON events(event_date);
CREATE INDEX idx_booking_user ON bookings(user_id);

-- ---------- 4. VIEW ----------
CREATE VIEW upcoming_events AS
SELECT e.event_id, e.title, e.event_date, v.name AS venue,
       t.type_name, t.price, t.available_seats
FROM events e
JOIN venues v ON e.venue_id = v.venue_id
JOIN ticket_types t ON t.event_id = e.event_id
WHERE e.event_date > NOW();

-- ---------- 5. TRIGGER (restore seats on cancel) ----------
DELIMITER //
CREATE TRIGGER trg_restore_seats
AFTER UPDATE ON bookings
FOR EACH ROW
BEGIN
  IF OLD.status = 'CONFIRMED' AND NEW.status = 'CANCELLED' THEN
    UPDATE ticket_types
    SET available_seats = available_seats + NEW.quantity
    WHERE type_id = NEW.type_id;
  END IF;
END//

-- ---------- 6. STORED PROCEDURE with TRANSACTION ----------
CREATE PROCEDURE sp_book_ticket(
  IN p_user INT, IN p_type INT, IN p_qty INT, IN p_method VARCHAR(20))
BEGIN
  DECLARE v_price DECIMAL(8,2);
  DECLARE v_avail INT;
  DECLARE v_booking INT;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    SELECT 'FAILED - rolled back' AS result;
  END;

  START TRANSACTION;
  SELECT price, available_seats INTO v_price, v_avail
    FROM ticket_types WHERE type_id = p_type FOR UPDATE;
  IF v_avail < p_qty THEN
    ROLLBACK;
    SELECT 'FAILED - not enough seats' AS result;
  ELSE
    UPDATE ticket_types SET available_seats = available_seats - p_qty
      WHERE type_id = p_type;
    INSERT INTO bookings (user_id, type_id, quantity) VALUES (p_user, p_type, p_qty);
    SET v_booking = LAST_INSERT_ID();
    INSERT INTO payments (booking_id, amount, method)
      VALUES (v_booking, v_price * p_qty, p_method);
    COMMIT;
    SELECT 'BOOKED' AS result, v_booking AS booking_id, v_price * p_qty AS amount;
  END IF;
END//
DELIMITER ;

