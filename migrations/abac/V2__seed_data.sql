-- Lab 7: seed-данные для демонстрации.
-- ВСЕ правила доступа — в таблице policies (JSONB). Ни одно из них
-- не закодировано в Python-коде. Изменение прав = UPDATE/INSERT в этой
-- таблице, без перезапуска приложения.

-- ---------- Пользователи ----------
INSERT INTO users (id, username) VALUES
    (1, 'manager_road'),       -- руководитель отдела дорожных работ
    (2, 'manager_clean'),      -- руководитель отдела уборки
    (3, 'exec_road_center'),   -- исполнитель: дорожные работы, центр
    (4, 'exec_road_north'),    -- исполнитель: дорожные работы, север
    (5, 'exec_clean_center'),  -- исполнитель: уборка, центр
    (6, 'inspector_center'),   -- проверяющий: центр
    (7, 'inspector_north');    -- проверяющий: север

-- ---------- Атрибуты субъектов ----------
-- role:       manager | executor | inspector
-- department: road_works | cleaning   (для manager/executor)
-- district:   center | north | south  (для executor/inspector)
INSERT INTO user_attributes (user_id, attr_key, attr_value) VALUES
    -- Руководители: role + department, без district (видят весь город)
    (1, 'role', 'manager'),
    (1, 'department', 'road_works'),
    (2, 'role', 'manager'),
    (2, 'department', 'cleaning'),

    -- Исполнители: role + department + district
    (3, 'role', 'executor'),
    (3, 'department', 'road_works'),
    (3, 'district', 'center'),
    (4, 'role', 'executor'),
    (4, 'department', 'road_works'),
    (4, 'district', 'north'),
    (5, 'role', 'executor'),
    (5, 'department', 'cleaning'),
    (5, 'district', 'center'),

    -- Проверяющие: role + district (любой department)
    (6, 'role', 'inspector'),
    (6, 'district', 'center'),
    (7, 'role', 'inspector'),
    (7, 'district', 'north');

-- ---------- Заявки (по 2 work_type × 3 district × 4 status ≈ достаточно) ----------
INSERT INTO requests (title, work_type, district, status) VALUES
    ('Яма на ул. Ленина',          'road_works', 'center', 'created'),
    ('Разметка на пр. Мира',       'road_works', 'center', 'done'),
    ('Ремонт бордюра на Садовой',  'road_works', 'north',  'in_progress'),
    ('Замена асфальта на Заводской','road_works','north',  'done'),
    ('Трещины на ул. Речной',      'road_works', 'south',  'created'),
    ('Уборка листьев на Парковой', 'cleaning',   'center', 'in_progress'),
    ('Мытьё остановки у Вокзала',  'cleaning',   'center', 'done'),
    ('Вывоз мусора на Школьной',   'cleaning',   'north',  'created'),
    ('Покраска урн на Летней',     'cleaning',   'north',  'done'),
    ('Уборка сквера у Ратуши',     'cleaning',   'south',  'confirmed');

-- ---------- Правила доступа (главное!) ----------
-- Формат condition:
--   "subject.role"        : "executor"                  — точное значение
--   "subject.department"  : "=resource.work_type"       — равно атрибуту ресурса
--   "subject.district"    : "=resource.district"
--   "resource.status"     : "in:done"                   — из списка значений
--
-- Пять правил закрывают всё ТЗ:
--
-- 1. manager видит все заявки своего department (по всему городу)
-- 2. executor видит заявки своего department + своего district
-- 3. inspector видит заявки любого department в своём district
-- 4. executor может менять статус (свои заявки, см. правило 2)
-- 5. inspector может подтверждать только done-заявки в своём district

INSERT INTO policies (action, effect, condition, description) VALUES
    ('view', 'allow',
     '{"subject.role": "manager", "subject.department": "=resource.work_type"}'::jsonb,
     'Руководитель видит все заявки своего отдела'),

    ('view', 'allow',
     '{"subject.role": "executor",
       "subject.department": "=resource.work_type",
       "subject.district":   "=resource.district"}'::jsonb,
     'Исполнитель видит заявки своего отдела и своего района'),

    ('view', 'allow',
     '{"subject.role": "inspector", "subject.district": "=resource.district"}'::jsonb,
     'Проверяющий видит все заявки своего района (любой отдел)'),

    ('change_status', 'allow',
     '{"subject.role": "executor",
       "subject.department": "=resource.work_type",
       "subject.district":   "=resource.district"}'::jsonb,
     'Исполнитель меняет статус своих заявок (created→in_progress→done)'),

    ('confirm', 'allow',
     '{"subject.role": "inspector",
       "subject.district": "=resource.district",
       "resource.status":  "in:done"}'::jsonb,
     'Проверяющий подтверждает только выполненные заявки в своём районе');