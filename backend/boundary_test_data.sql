USE pet_crm_db;

-- 边界场景测试数据
-- 1. 退房未收：已退房(status=checked_out)，但payment_status=unpaid
INSERT INTO boardings (pet_id, kennel_id, check_in, check_out, daily_fee, total_fee, status, remark, payment_status, paid_amount, paid_at, created_at)
VALUES (1, 1, '2025-06-01 10:00:00', '2025-06-05 14:00:00', 200.00, 1000.00, 'checked_out', '退房未收测试', 'unpaid', 0.00, NULL, NOW());

-- 2. 退房部分收：已退房，已收部分款项
INSERT INTO boardings (pet_id, kennel_id, check_in, check_out, daily_fee, total_fee, status, remark, payment_status, paid_amount, paid_at, created_at)
VALUES (1, 2, '2025-06-10 10:00:00', '2025-06-12 14:00:00', 150.00, 450.00, 'checked_out', '退房部分收测试', 'unpaid', 200.00, '2025-06-10 10:00:00', NOW());

-- 3. 进行中已收：还在住(status=checked_in)，但已提前收款
INSERT INTO boardings (pet_id, kennel_id, check_in, check_out, daily_fee, total_fee, status, remark, payment_status, paid_amount, paid_at, created_at)
VALUES (2, 3, '2025-06-15 10:00:00', NULL, 180.00, 0.00, 'checked_in', '进行中已收测试', 'paid', 900.00, '2025-06-15 10:00:00', NOW());

-- 4. 退房已收：正常情况
INSERT INTO boardings (pet_id, kennel_id, check_in, check_out, daily_fee, total_fee, status, remark, payment_status, paid_amount, paid_at, created_at)
VALUES (2, 4, '2025-06-18 10:00:00', '2025-06-20 14:00:00', 250.00, 750.00, 'checked_out', '退房已收测试', 'paid', 750.00, '2025-06-20 14:00:00', NOW());

-- 训练边界场景
-- 5. 训练完成未收：所有课时完成(status=completed)，但payment_status=unpaid
INSERT INTO training_orders (pet_id, course_id, trainer_id, total_sessions, used_sessions, amount, status, payment_status, paid_amount, paid_at, created_at)
VALUES (1, 1, 1, 5, 5, 2500.00, 'completed', 'unpaid', 0.00, NULL, NOW());

SET @order5_id = LAST_INSERT_ID();
INSERT INTO training_sessions (order_id, trainer_id, session_date, duration_minutes, status, content, effect, created_at) VALUES
(@order5_id, 1, '2025-06-02', 60, 'completed', '课时1', '良好', NOW()),
(@order5_id, 1, '2025-06-04', 60, 'completed', '课时2', '良好', NOW()),
(@order5_id, 1, '2025-06-06', 60, 'completed', '课时3', '良好', NOW()),
(@order5_id, 1, '2025-06-08', 60, 'completed', '课时4', '良好', NOW()),
(@order5_id, 1, '2025-06-10', 60, 'completed', '课时5', '良好', NOW());

-- 6. 训练未完成已收：订单还在进行中(status=active)，但已全额预付
INSERT INTO training_orders (pet_id, course_id, trainer_id, total_sessions, used_sessions, amount, status, payment_status, paid_amount, paid_at, created_at)
VALUES (2, 2, 2, 10, 3, 5000.00, 'active', 'paid', 5000.00, '2025-06-15 10:00:00', NOW());

SET @order6_id = LAST_INSERT_ID();
INSERT INTO training_sessions (order_id, trainer_id, session_date, duration_minutes, status, content, effect, created_at) VALUES
(@order6_id, 2, '2025-06-16', 90, 'completed', '课时1', '良好', NOW()),
(@order6_id, 2, '2025-06-18', 90, 'completed', '课时2', '良好', NOW()),
(@order6_id, 2, '2025-06-20', 90, 'completed', '课时3', '良好', NOW());

-- 7. 训练中部分收：订单进行中，已收部分款项
INSERT INTO training_orders (pet_id, course_id, trainer_id, total_sessions, used_sessions, amount, status, payment_status, paid_amount, paid_at, created_at)
VALUES (1, 1, 1, 8, 4, 4000.00, 'active', 'unpaid', 2000.00, '2025-06-10 10:00:00', NOW());

SET @order7_id = LAST_INSERT_ID();
INSERT INTO training_sessions (order_id, trainer_id, session_date, duration_minutes, status, content, effect, created_at) VALUES
(@order7_id, 1, '2025-06-12', 60, 'completed', '课时1', '良好', NOW()),
(@order7_id, 1, '2025-06-14', 60, 'completed', '课时2', '良好', NOW()),
(@order7_id, 1, '2025-06-17', 60, 'completed', '课时3', '良好', NOW()),
(@order7_id, 1, '2025-06-19', 60, 'completed', '课时4', '良好', NOW());
