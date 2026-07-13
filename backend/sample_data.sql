-- ============================================================
-- DRIVING SCHOOL SAMPLE DATA
-- Password for all test users: password123
-- ============================================================

-- ---- CLEANUP: truncate all data except roles and admin user ----
TRUNCATE TABLE
    practice_schedule,
    group_schedule,
    email_verification,
    study_plan,
    study_request,
    practice_group_study,
    instructor_category_transmission,
    "group",
    vehicle,
    cabinet,
    category_transmission,
    category,
    transmission
RESTART IDENTITY CASCADE;

DELETE FROM "user"
WHERE role_id IN (
    SELECT id FROM role WHERE name IN ('student', 'instructor')
);

SELECT setval(
    pg_get_serial_sequence('"user"', 'id'),
    COALESCE((SELECT MAX(id) FROM "user"), 0) + 1,
    false
);

-- ============================================================
-- REFERENCE DATA
-- ============================================================

INSERT INTO transmission (id, name) VALUES
    (1, 'Механічна'),
    (2, 'Автоматична');

-- A=15, B=20, C=25, D=25 уроків, тривалість 2 години
INSERT INTO category (id, name, theory_lessons_amount, theory_lesson_duration, age_to_get) VALUES
    (1, 'B', 20, '02:00:00', 18),
    (2, 'A', 15, '02:00:00', 16),
    (3, 'C', 25, '02:00:00', 21),
    (4, 'D', 25, '02:00:00', 21);

INSERT INTO category_transmission (category_id, transmission_id, practice_lessons_amount, practice_lesson_duration, description, is_active) VALUES
    (1, 1, 20, '02:00:00', 'Категорія B, механічна коробка передач',    true),
    (1, 2, 20, '02:00:00', 'Категорія B, автоматична коробка передач', true),
    (2, 1, 15, '02:00:00', 'Категорія A, механічна коробка передач',    true),
    (3, 1, 25, '02:00:00', 'Категорія C, механічна коробка передач',    true),
    (3, 2, 25, '02:00:00', 'Категорія C, автоматична коробка передач', false),
    (4, 1, 25, '02:00:00', 'Категорія D, механічна коробка передач',    true);

INSERT INTO cabinet (id, name, capacity, is_active) VALUES
    (1, 'Кабінет 101', 30, true),
    (2, 'Кабінет 202', 25, true),
    (3, 'Кабінет 303', 20, false);

-- ============================================================
-- USERS
-- ============================================================

-- instructor3: активний, але email не підтверджено
WITH role_instr AS (SELECT id FROM role WHERE name = 'instructor')
INSERT INTO "user" (email, first_name, last_name, patronymic, is_active, is_email_verified, birthday, hashed_password, role_id)
SELECT v.email, v.fn, v.ln, v.pat, v.act, v.ev, v.bd::date, v.pw, (SELECT id FROM role_instr)
FROM (VALUES
    ('instructor1@example.com', 'Олексій', 'Іванченко', 'Миколайович'::text, true,  true,  '1985-03-15', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('instructor2@example.com', 'Марина',  'Петренко',  'Василівна'::text,   true,  true,  '1978-07-22', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('instructor3@example.com', 'Дмитро',  'Коваленко', NULL::text,          true,  false, '1990-11-05', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('instructor4@example.com', 'Олена',   'Мельник',   NULL::text,          true,  true,  '1982-04-30', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK')
) AS v(email, fn, ln, pat, act, ev, bd, pw);

-- student3: email не підтверджено  |  student8: email не підтверджено
WITH role_student AS (SELECT id FROM role WHERE name = 'student')
INSERT INTO "user" (email, first_name, last_name, patronymic, is_active, is_email_verified, birthday, hashed_password, role_id)
SELECT v.email, v.fn, v.ln, v.pat, v.act, v.ev, v.bd::date, v.pw, (SELECT id FROM role_student)
FROM (VALUES
    ('student1@example.com',  'Анна',     'Шевченко',  'Олексіївна'::text, true,  true,  '2000-01-15', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student2@example.com',  'Максим',   'Бойко',     'Петрович'::text,   true,  true,  '1999-06-20', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student3@example.com',  'Ірина',    'Лисенко',   NULL::text,         true,  false, '2001-09-10', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student4@example.com',  'Сергій',   'Кравченко', NULL::text,         true,  true,  '2000-03-25', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student5@example.com',  'Поліна',   'Романченко','Сергіївна'::text,  true,  true,  '2002-12-05', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student6@example.com',  'Андрій',   'Мороз',     NULL::text,         true,  true,  '1998-08-14', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student7@example.com',  'Катерина', 'Ткаченко',  NULL::text,         true,  true,  '2003-02-28', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student8@example.com',  'Дарина',   'Гриценко',  'Василівна'::text,  true,  false, '2001-07-17', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student9@example.com',  'Олег',     'Захаренко', NULL::text,         true,  true,  '1997-04-03', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student10@example.com', 'Тетяна',   'Марченко',  NULL::text,         true,  true,  '2000-11-22', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student11@example.com', 'Михайло',  'Семенко',   'Іванович'::text,   true,  true,  '2001-02-16', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK'),
    ('student12@example.com', 'Надія',    'Приходько',  'Андріївна'::text,  true,  true,  '1998-05-19', '$2b$12$C9YJ/L0u4TNcSWqor/5/Cu5Z14wndA.5dgbC6bZL68oEwUjVfrcmK')
) AS v(email, fn, ln, pat, act, ev, bd, pw);

-- ============================================================
-- INSTRUCTOR QUALIFICATIONS
-- ============================================================

WITH instructors AS (
    SELECT email, id FROM "user"
    WHERE email IN (
        'instructor1@example.com', 'instructor2@example.com',
        'instructor3@example.com', 'instructor4@example.com'
    )
)
INSERT INTO instructor_category_transmission (instructor_id, category_id, transmission_id)
SELECT i.id, v.cat_id, v.trans_id
FROM (VALUES
    ('instructor1@example.com', 1, 1),
    ('instructor1@example.com', 1, 2),
    ('instructor2@example.com', 2, 1),
    ('instructor2@example.com', 3, 1),
    ('instructor3@example.com', 1, 1),
    ('instructor4@example.com', 1, 1),
    ('instructor4@example.com', 3, 1)
) AS v(email, cat_id, trans_id)
JOIN instructors i ON i.email = v.email;

-- ============================================================
-- VEHICLES
-- ============================================================

INSERT INTO vehicle (id, brand, model, manufacture_year, license_plate, category_id, transmission_id, is_active) VALUES
    (1, 'Volkswagen', 'Golf',    2019, 'AA1234BB', 1, 1, true),
    (2, 'Ford',       'Focus',   2020, 'AA5678CC', 1, 1, true),
    (3, 'Skoda',      'Octavia', 2022, 'AA9012DD', 1, 1, true),
    (4, 'Toyota',     'Corolla', 2021, 'BB1234EE', 1, 2, true),
    (5, 'Hyundai',    'Accent',  2018, 'BB5678FF', 1, 2, false),
    (6, 'Honda',      'CB500F',  2020, 'CC1234GG', 2, 1, true),
    (7, 'Mercedes',   'Actros',  2017, 'DD1234HH', 3, 1, true),
    (8, 'Renault',    'Master',  2019, 'DD5678II', 3, 1, false);

-- ============================================================
-- GROUPS
-- ============================================================
-- Група 1: ЗАВЕРШЕНА — B/Механіка, завершена ~6 місяців тому
-- Група 2: НАВЧАЄТЬСЯ — B/Автомат, активна (розпочата 28 днів тому)
-- Група 3: НАВЧАЄТЬСЯ — C/Механіка, активна (розпочата 42 дні тому)
-- Група 4: СТВОРЕНА  — A/Механіка, сформована 3 дні тому, розкладу ще немає
-- Група 5: СТВОРЕНА  — B/Механіка, сформована сьогодні, розкладу ще немає

WITH instructors AS (
    SELECT email, id FROM "user"
    WHERE email IN (
        'instructor1@example.com', 'instructor2@example.com', 'instructor3@example.com'
    )
)
INSERT INTO "group" (id, name, created_date, category_id, instructor_id, study_status, theory_lessons_amount, theory_lesson_duration, max_students)
SELECT v.gid, v.gname, v.gdate::date, v.cat_id, i.id, v.gstatus::group_study_status, v.tla, v.tld::time, v.ms
FROM (VALUES
    (1, 'Група-B-2024',   CURRENT_DATE - 200, 1, 'instructor1@example.com', 'FINISHED', 20, '02:00:00', 30),
    (2, 'Група-B-1-2025', CURRENT_DATE -  28, 1, 'instructor1@example.com', 'STUDYING', 20, '02:00:00', 30),
    (3, 'Група-C-2025',   CURRENT_DATE -  42, 3, 'instructor2@example.com', 'STUDYING', 25, '02:00:00', 25),
    (4, 'Група-A-2025',   CURRENT_DATE -   3, 2, 'instructor2@example.com', 'CREATED',  15, '02:00:00', 15),
    (5, 'Група-B-2-2025', CURRENT_DATE,       1, 'instructor3@example.com', 'CREATED',  20, '02:00:00', 20)
) AS v(gid, gname, gdate, cat_id, instr_email, gstatus, tla, tld, ms)
JOIN instructors i ON i.email = v.instr_email;

-- ============================================================
-- PRACTICE GROUP STUDY
-- ============================================================

INSERT INTO practice_group_study (group_id, transmission_id, practice_lessons_amount, practice_lesson_duration) VALUES
    (1, 1, 20, '02:00:00'),
    (2, 2, 20, '02:00:00'),
    (3, 1, 25, '02:00:00'),
    (4, 1, 15, '02:00:00');

-- ============================================================
-- STUDY REQUESTS
-- ============================================================

WITH students AS (
    SELECT email, id FROM "user" WHERE email LIKE 'student%@example.com'
)
INSERT INTO study_request (student_id, request_status, category_id, transmission_id)
SELECT s.id, v.req_status::study_request_status, v.cat_id, v.trans_id
FROM (VALUES
    ('student1@example.com',  'ACCEPTED', 1, 1),
    ('student2@example.com',  'ACCEPTED', 1, 1),
    ('student4@example.com',  'ACCEPTED', 1, 2),
    ('student5@example.com',  'ACCEPTED', 1, 2),
    ('student6@example.com',  'ACCEPTED', 3, 1),
    ('student7@example.com',  'ACCEPTED', 3, 1),
    ('student9@example.com',  'PENDING',  2, 1),
    ('student10@example.com', 'PENDING',  1, 2),
    ('student7@example.com',  'REJECTED', 1, 2),
    ('student11@example.com',  'ACCEPTED', 1, 1),
    ('student12@example.com',  'ACCEPTED', 1, 1)
) AS v(email, req_status, cat_id, trans_id)
JOIN students s ON s.email = v.email;

-- ============================================================
-- STUDY PLANS
-- ============================================================
-- Обидва студенти у завершеній групі мають зараховану теорію.
-- student1: практика в процесі (є заплановані заняття).
-- student2: практика ще не розпочата (занять не заплановано).

WITH students AS (
    SELECT email, id FROM "user" WHERE email LIKE 'student%@example.com'
)
INSERT INTO study_plan (student_id, category_id, transmission_id, passed_theory, passed_practice, group_id)
SELECT s.id, v.cat_id, v.trans_id, v.pt, v.pp, v.gid
FROM (VALUES
    ('student1@example.com', 1, 1, true,  false, 1),
    ('student2@example.com', 1, 1, true,  false, 1),
    ('student4@example.com', 1, 2, false, false, 2),
    ('student5@example.com', 1, 2, false, false, 2),
    ('student6@example.com', 3, 1, false, false, 3),
    ('student7@example.com', 3, 1, false, false, 3),
    ('student11@example.com', 1, 1, true,  true, 1),
    ('student12@example.com', 1, 1, true,  false, 1)
) AS v(email, cat_id, trans_id, pt, pp, gid)
JOIN students s ON s.email = v.email;

-- ============================================================
-- GROUP SCHEDULE (теоретичні заняття — 2-3 на тиждень, крок = 3 дні)
-- ============================================================
-- Група 1 (ЗАВЕРШЕНА): 20 занять, всі в минулому.
--   generate_series(0,57,3) → 0,3,...,57 = 20 значень
--   Діапазон: CURRENT_DATE-175 до CURRENT_DATE-118 (всі в минулому) ✓
--
-- Група 2 (НАВЧАЄТЬСЯ): 20 занять, ~10 минулих + ~10 майбутніх.
--   generate_series(0,57,3) → 20 значень
--   Діапазон: CURRENT_DATE-28 до CURRENT_DATE+29 ✓
--
-- Група 3 (НАВЧАЄТЬСЯ): 25 занять, ~14 минулих + 1 сьогодні + ~10 майбутніх.
--   generate_series(0,72,3) → 0,3,...,72 = 25 значень
--   Діапазон: CURRENT_DATE-42 до CURRENT_DATE+30 ✓
--
-- Групи 4 і 5 (СТВОРЕНІ): розкладу ще немає.

WITH instructors AS (
    SELECT email, id FROM "user"
    WHERE email IN ('instructor1@example.com', 'instructor2@example.com')
)
INSERT INTO group_schedule (date, start_time, end_time, group_id, cabinet_id, instructor_id)
SELECT s.lesson_date, s.st::time, s.et::time, s.group_id, s.cabinet_id, i.id
FROM (
    SELECT CURRENT_DATE - 175 + n AS lesson_date, '08:00' AS st, '10:00' AS et,
           1 AS group_id, 1 AS cabinet_id, 'instructor1@example.com' AS instr_email
    FROM generate_series(0, 57, 3) n
    UNION ALL
    SELECT CURRENT_DATE - 26 + n, '10:00', '12:00',
           2, 1, 'instructor1@example.com'
    FROM generate_series(0, 57, 3) n
    UNION ALL
    SELECT CURRENT_DATE - 42 + n, '14:00', '16:00',
           3, 2, 'instructor2@example.com'
    FROM generate_series(0, 72, 3) n
) s
JOIN instructors i ON i.email = s.instr_email;

-- ============================================================
-- PRACTICE SCHEDULE
-- ============================================================
-- Правила:
--   • Студенти в групах НАВЧАЄТЬСЯ — практичного розкладу немає.
--   • Студенти у ЗАВЕРШЕНІЙ групі:
--       - student1: 20 занять в процесі (10 минулих + 10 майбутніх), авто 1.
--       - student2: занять не заплановано.
--       - student11: 20 занять у минулому, авто 1.

WITH
    instr1 AS (SELECT id FROM "user" WHERE email = 'instructor1@example.com'),
    st1    AS (SELECT id FROM "user" WHERE email = 'student1@example.com')
INSERT INTO practice_schedule (date, start_time, end_time, instructor_id, student_id, vehicle_id)
SELECT
    CURRENT_DATE - 28 + n,
    '08:00:00'::time,
    '10:00:00'::time,
    (SELECT id FROM instr1),
    (SELECT id FROM st1),
    1
FROM generate_series(0, 57, 3) n;

WITH
    instr1 AS (SELECT id FROM "user" WHERE email = 'instructor1@example.com'),
    st11    AS (SELECT id FROM "user" WHERE email = 'student11@example.com'),
    generated AS (
        SELECT
            n,
            make_time(
                (12 + (floor(random() * 4)::int * 2)),0,0
            ) AS start_at
        FROM generate_series(0, 19, 1) n
    )
INSERT INTO practice_schedule (date, start_time, end_time, instructor_id, student_id, vehicle_id)
SELECT
    CURRENT_DATE - 28 + n,
    start_at,
    (start_at + interval '2 hours')::time,
    (SELECT id FROM instr1),
    (SELECT id FROM st11),
    1
FROM generated;

-- ============================================================
-- RESET SEQUENCES (after explicit-ID inserts)
-- ============================================================

SELECT setval(pg_get_serial_sequence('transmission', 'id'),  (SELECT MAX(id) FROM transmission),  true);
SELECT setval(pg_get_serial_sequence('category', 'id'),      (SELECT MAX(id) FROM category),      true);
SELECT setval(pg_get_serial_sequence('cabinet', 'id'),       (SELECT MAX(id) FROM cabinet),       true);
SELECT setval(pg_get_serial_sequence('vehicle', 'id'),       (SELECT MAX(id) FROM vehicle),       true);
SELECT setval(pg_get_serial_sequence('"group"', 'id'),       (SELECT MAX(id) FROM "group"),       true);

-- ============================================================
-- EMAIL VERIFICATION TOKENS
-- ============================================================

WITH users AS (
    SELECT email, id FROM "user"
    WHERE email IN (
        'student3@example.com', 'student8@example.com',
        'instructor3@example.com'
    )
)
INSERT INTO email_verification (user_id, token, issue_at)
SELECT u.id, v.token, v.issued
FROM (VALUES
    ('student3@example.com',    'a1b2c3d4-e5f6-7890-abcd-ef1234567890', NOW() - INTERVAL  '2 hours'),
    ('student8@example.com',    'b2c3d4e5-f6a7-8901-bcde-f12345678901', NOW() - INTERVAL '30 hours'),
    ('instructor3@example.com', 'c3d4e5f6-a7b8-9012-cdef-123456789012', NOW() - INTERVAL  '1 hour')
) AS v(email, token, issued)
JOIN users u ON u.email = v.email;
