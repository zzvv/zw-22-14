USE pet_crm_db;

INSERT INTO customers (name, phone) VALUES 
('张三', '13800000001'),
('李四', '13800000002')
ON DUPLICATE KEY UPDATE name=name;

INSERT INTO pets (owner_id, name, breed) VALUES 
(1, '旺财', '金毛'),
(2, '贝贝', '边牧')
ON DUPLICATE KEY UPDATE name=name;

INSERT INTO sale_orders (customer_id, total_amount, paid_amount, status, created_at) VALUES 
(1, 168, 168, 'paid', '2026-06-15 10:00:00'),
(1, 45, 0, 'unpaid', '2026-06-16 11:00:00'),
(2, 68, 30, 'unpaid', '2026-06-17 14:00:00'),
(1, 213, 213, 'paid', '2026-06-18 09:00:00');

INSERT INTO boardings (pet_id, kennel_id, check_in, check_out, daily_fee, total_fee, status, created_at) VALUES 
(1, 1, '2026-06-10 14:00:00', '2026-06-15 12:00:00', 100, 500, 'checked_out', '2026-06-10 14:00:00'),
(2, 2, '2026-06-16 10:00:00', NULL, 120, 0, 'checked_in', '2026-06-16 10:00:00'),
(1, 3, '2026-06-18 14:00:00', '2026-06-20 12:00:00', 100, 200, 'checked_out', '2026-06-18 14:00:00');

INSERT INTO training_orders (pet_id, course_id, trainer_id, total_sessions, used_sessions, amount, status, created_at) VALUES 
(1, 1, 1, 10, 10, 1200, 'completed', '2026-06-01 10:00:00'),
(2, 2, 1, 8, 4, 800, 'active', '2026-06-10 14:00:00');

INSERT INTO training_sessions (order_id, trainer_id, session_date, duration_minutes, status, created_at) VALUES 
(1, 1, '2026-06-05 10:00:00', 45, 'completed', '2026-06-05 10:00:00'),
(1, 1, '2026-06-08 10:00:00', 45, 'completed', '2026-06-08 10:00:00'),
(1, 1, '2026-06-10 10:00:00', 45, 'completed', '2026-06-10 10:00:00'),
(1, 1, '2026-06-12 10:00:00', 45, 'completed', '2026-06-12 10:00:00'),
(1, 1, '2026-06-15 10:00:00', 45, 'completed', '2026-06-15 10:00:00'),
(1, 1, '2026-06-17 10:00:00', 45, 'completed', '2026-06-17 10:00:00'),
(2, 1, '2026-06-12 14:00:00', 30, 'completed', '2026-06-12 14:00:00'),
(2, 1, '2026-06-15 14:00:00', 30, 'completed', '2026-06-15 14:00:00'),
(2, 1, '2026-06-18 14:00:00', 30, 'completed', '2026-06-18 14:00:00'),
(2, 1, '2026-06-20 14:00:00', 30, 'scheduled', '2026-06-20 14:00:00');

SELECT 'Test data inserted' as status;
