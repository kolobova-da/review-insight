-- Lab 7: схема для ABAC-сервиса (БД `abac`, отдельная от `reviews`)

CREATE TABLE users (
    id       SERIAL PRIMARY KEY,
    username TEXT NOT NULL UNIQUE
);

-- Атрибуты субъекта: role, department, district, ...
-- Никаких Enum — добавление новой роли = INSERT, без пересборки приложения
CREATE TABLE user_attributes (
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    attr_key   TEXT NOT NULL,
    attr_value TEXT NOT NULL,
    PRIMARY KEY (user_id, attr_key)
);

CREATE INDEX idx_user_attributes_key_value
    ON user_attributes(attr_key, attr_value);

-- Заявки. Атрибуты ресурса: work_type, district, status
CREATE TABLE requests (
    id         SERIAL PRIMARY KEY,
    title      TEXT NOT NULL,
    work_type  TEXT NOT NULL,
    district   TEXT NOT NULL,
    status     TEXT NOT NULL DEFAULT 'created',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_request_status
        CHECK (status IN ('created', 'in_progress', 'done', 'confirmed'))
);

CREATE INDEX idx_requests_work_type ON requests(work_type);
CREATE INDEX idx_requests_district  ON requests(district);
CREATE INDEX idx_requests_status    ON requests(status);

-- Правила доступа в JSONB. Всё знание о ролях — здесь, не в коде.
CREATE TABLE policies (
    id          SERIAL PRIMARY KEY,
    action      TEXT NOT NULL,           -- 'view', 'change_status', 'confirm'
    effect      TEXT NOT NULL DEFAULT 'allow',
    condition   JSONB NOT NULL,
    description TEXT,
    CONSTRAINT ck_policy_effect CHECK (effect IN ('allow', 'deny'))
);

CREATE INDEX idx_policies_action ON policies(action);