USE rent_a_room_practice;

-- 1. All bookings with guest and room names, retaining deleted-room bookings.
SELECT
    b.id,
    u.name AS guest,
    COALESCE(r.name, '(deleted room)') AS room,
    b.check_in,
    b.check_out,
    DATEDIFF(b.check_out, b.check_in) AS nights
FROM bookings AS b
JOIN users AS u ON u.id = b.user_id
LEFT JOIN rooms AS r ON r.id = b.room_id
ORDER BY b.check_in, b.id;

-- 2. Number of bookings per user, including users with no bookings.
SELECT u.id, u.name, COUNT(b.id) AS booking_count
FROM users AS u
LEFT JOIN bookings AS b ON b.user_id = u.id
GROUP BY u.id, u.name
ORDER BY booking_count DESC, u.id;

-- 3. Rooms that have never been booked (IDs 5 and 6 in the seed data).
SELECT r.*
FROM rooms AS r
WHERE NOT EXISTS (
    SELECT 1 FROM bookings AS b WHERE b.room_id = r.id
)
ORDER BY r.id;

-- 4. Users with no bookings (Lina Rossi in the seed data).
SELECT u.*
FROM users AS u
WHERE NOT EXISTS (
    SELECT 1 FROM bookings AS b WHERE b.user_id = u.id
)
ORDER BY u.id;

-- 5. Bookings checking in during December 2026.
SELECT *
FROM bookings
WHERE check_in >= '2026-12-01 00:00:00'
  AND check_in < '2027-01-01 00:00:00'
ORDER BY check_in, id;

-- 6. Rooms available for a stay, using check-in-inclusive/check-out-exclusive
-- intervals. A checkout exactly at the requested check-in does not overlap.
SET @requested_check_in = '2026-12-03 15:00:00';
SET @requested_check_out = '2026-12-06 11:00:00';

SELECT r.*
FROM rooms AS r
WHERE NOT EXISTS (
    SELECT 1
    FROM bookings AS b
    WHERE b.room_id = r.id
      AND b.check_in < @requested_check_out
      AND b.check_out > @requested_check_in
)
ORDER BY r.id;

-- 7. Explore ON DELETE SET NULL without keeping the deletion.
-- Execute this entire transaction on the same connection.
START TRANSACTION;
DELETE FROM rooms WHERE id = 1;
SELECT id, user_id, room_id FROM bookings WHERE id IN (1, 6, 9);
ROLLBACK;

-- Room 1 and its booking references are restored by ROLLBACK.
SELECT id, user_id, room_id FROM bookings WHERE id IN (1, 6, 9);
