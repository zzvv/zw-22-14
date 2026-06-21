USE pet_crm_db;

ALTER TABLE boardings 
ADD COLUMN payment_status VARCHAR(20) DEFAULT 'unpaid',
ADD COLUMN paid_amount DECIMAL(10,2) DEFAULT 0,
ADD COLUMN paid_at DATETIME;

ALTER TABLE training_orders 
ADD COLUMN payment_status VARCHAR(20) DEFAULT 'unpaid',
ADD COLUMN paid_amount DECIMAL(10,2) DEFAULT 0,
ADD COLUMN paid_at DATETIME;

UPDATE boardings SET payment_status = CASE 
    WHEN status = 'checked_out' AND total_fee > 0 THEN 'paid'
    ELSE 'unpaid' 
END,
paid_amount = CASE 
    WHEN status = 'checked_out' AND total_fee > 0 THEN total_fee
    ELSE 0 
END,
paid_at = CASE 
    WHEN status = 'checked_out' AND total_fee > 0 THEN check_out
    ELSE NULL 
END;

UPDATE training_orders SET payment_status = CASE 
    WHEN status = 'completed' THEN 'paid'
    ELSE 'unpaid' 
END,
paid_amount = CASE 
    WHEN status = 'completed' THEN amount
    ELSE 0 
END,
paid_at = CASE 
    WHEN status = 'completed' THEN created_at
    ELSE NULL 
END;

INSERT INTO boardings (pet_id, kennel_id, check_in, check_out, daily_fee, status, total_fee, payment_status, paid_amount, paid_at, created_at) VALUES 
(1, 1, '2026-06-08 14:00:00', '2026-06-13 12:00:00', 100, 'checked_out', 500, 'unpaid', 0, NULL, '2026-06-08 14:00:00');

INSERT INTO training_orders (pet_id, course_id, trainer_id, total_sessions, used_sessions, amount, status, payment_status, paid_amount, paid_at, created_at) VALUES 
(1, 1, 1, 10, 7, 1200, 'active', 'paid', 1200, '2026-06-02 10:00:00', '2026-06-02 10:00:00');

INSERT INTO training_sessions (order_id, trainer_id, session_date, duration_minutes, status, created_at) VALUES 
(LAST_INSERT_ID(), 1, '2026-06-13 10:00:00', 45, 'completed', '2026-06-13 10:00:00'),
(LAST_INSERT_ID(), 1, '2026-06-14 10:00:00', 45, 'completed', '2026-06-14 10:00:00'),
(LAST_INSERT_ID(), 1, '2026-06-16 10:00:00', 45, 'completed', '2026-06-16 10:00:00'),
(LAST_INSERT_ID(), 1, '2026-06-19 10:00:00', 45, 'scheduled', '2026-06-19 10:00:00');

UPDATE training_orders SET used_sessions = 7 WHERE id = LAST_INSERT_ID();

UPDATE training_orders SET payment_status = 'unpaid', paid_amount = 0, paid_at = NULL WHERE id = 1;

UPDATE boardings SET payment_status = 'unpaid', paid_amount = 0, paid_at = NULL WHERE id = 1;

SELECT 'Migration completed' as status;
