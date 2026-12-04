-- Standalone MySQL practice database matching the application's models.
-- Run once against a MySQL server. This script does not drop existing data.
-- Prices are whole units, matching price_per_night: int in the application.

CREATE DATABASE rent_a_room_practice CHARACTER SET utf8mb4;
USE rent_a_room_practice;

CREATE TABLE users (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(254) NOT NULL,
    phone VARCHAR(40) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT uq_users_email UNIQUE (email)
) ENGINE = InnoDB;

CREATE TABLE rooms (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(150) NOT NULL,
    price_per_night INT NOT NULL,
    bedrooms FLOAT NOT NULL,
    bathrooms FLOAT NOT NULL,
    PRIMARY KEY (id)
) ENGINE = InnoDB;

CREATE TABLE bookings (
    id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    room_id INT NULL,
    check_in DATETIME NOT NULL,
    check_out DATETIME NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_bookings_user
        FOREIGN KEY (user_id) REFERENCES users (id)
        ON DELETE RESTRICT,
    CONSTRAINT fk_bookings_room
        FOREIGN KEY (room_id) REFERENCES rooms (id)
        ON DELETE SET NULL
) ENGINE = InnoDB;

START TRANSACTION;

INSERT INTO users (id, name, email, phone) VALUES
    (1, 'Deniz Yilmaz', 'deniz@example.com', '+12025550101'),
    (2, 'Maya Chen',    'maya@example.com',  '+12025550102'),
    (3, 'Alex Morgan',  'alex@example.com',  '+12025550103'),
    (4, 'Ece Kaya',     'ece@example.com',   '+12025550104'),
    (5, 'Sam Taylor',   'sam@example.com',   '+12025550105'),
    (6, 'Lina Rossi',   'lina@example.com',  '+12025550106');

INSERT INTO rooms (id, name, price_per_night, bedrooms, bathrooms) VALUES
    (1, 'Sunny Studio',       80, 0.5, 1.0),
    (2, 'City Apartment',    120, 1.0, 1.0),
    (3, 'Garden House',      180, 2.0, 1.5),
    (4, 'Seaside Villa',     300, 3.0, 2.5),
    (5, 'Mountain Cabin',    150, 2.0, 1.0),
    (6, 'Budget Single',      50, 1.0, 0.5);

INSERT INTO bookings (id, user_id, room_id, check_in, check_out) VALUES
    ( 1, 1, 1, '2026-11-01 15:00:00', '2026-11-04 11:00:00'),
    ( 2, 2, 2, '2026-11-05 15:00:00', '2026-11-07 11:00:00'),
    ( 3, 3, 3, '2026-11-10 15:00:00', '2026-11-15 11:00:00'),
    ( 4, 1, 2, '2026-12-01 15:00:00', '2026-12-05 11:00:00'),
    ( 5, 4, 4, '2026-12-02 15:00:00', '2026-12-09 11:00:00'),
    ( 6, 2, 1, '2026-12-10 15:00:00', '2026-12-12 11:00:00'),
    ( 7, 3, 4, '2026-12-15 15:00:00', '2026-12-20 11:00:00'),
    ( 8, 4, 3, '2026-12-21 15:00:00', '2026-12-24 11:00:00'),
    ( 9, 1, 1, '2027-01-02 15:00:00', '2027-01-06 11:00:00'),
    (10, 2, 2, '2027-01-10 15:00:00', '2027-01-13 11:00:00'),
    (11, 4, 4, '2027-01-15 15:00:00', '2027-01-22 11:00:00'),
    -- Represents a historical booking whose room was deleted.
    (12, 5, NULL, '2026-10-01 15:00:00', '2026-10-03 11:00:00');

COMMIT;

SELECT 'users' AS table_name, COUNT(*) AS row_count FROM users
UNION ALL
SELECT 'rooms', COUNT(*) FROM rooms
UNION ALL
SELECT 'bookings', COUNT(*) FROM bookings;
