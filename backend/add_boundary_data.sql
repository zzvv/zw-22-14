USE pet_crm_db;

DELETE FROM training_sessions WHERE order_id > 2;
DELETE FROM training_orders WHERE id > 2;
DELETE FROM boardings WHERE id > 3;

INSERT INTO boardings (pet_id, kennel_id, check_in, check_out, daily_fee, status, total_fee, payment_status, paid_amount, paid_at, created_at) VALUES 
(1, 1, '2026-06-09 14:00:00', '2026-06-14 12:00:00', 100, 'checked_out', 500, 'unpaid', 0, NULL, '2026-06-09 14:00:00');

UPDATE training_orders SET payment_status = 'unpaid', paid_amount = 0, paid_at = NULL WHERE id = 1;

INSERT INTO training_orders (pet_id, course_id, trainer_id, total_sessions, used_sessions, amount, status, payment_status, paid_amount, paid_at, created_at) VALUES 
(1, 1, 1, 10, 3, 1500, 'active', 'paid', 1500, '2026-06-10 10:00:00', '2026-06-10 10:00:00');

SET @oid = LAST_INSERT_ID();

INSERT INTO training_sessions (order_id, trainer_id, session_date, duration_minutes, status, created_at) VALUES 
(@oid, 1, '2026-06-14 10:00:00', 50, 'completed', '2026-06-14 10:00:00'),
(@oid, 1, '2026-06-16 10:00:00', 50, 'completed', '2026-06-16 10:00:00'),
(@oid, 1, '2026-06-18 10:00:00', 50, 'completed', '2026-06-18 10:00:00');

UPDATE training_orders SET used_sessions = 3 WHERE id = @oid;

UPDATE boardings SET payment_status = 'paid', paid_amount = 500, paid_at = check_out WHERE id = 3;

SELECT 'OK' as status;
