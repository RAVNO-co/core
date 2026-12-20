-- name: select_user
SELECT
    users.id,
    users.nickname,
    EXISTS(
        SELECT 1
        FROM external_ids
        WHERE users.id = external_ids.user_id
    ) AS is_real
FROM users;


-- name: upsert_user
-- param: id uuid
-- param: nickname str
INSERT INTO users (id, nickname)
VALUES (:id, :nickname)
ON CONFLICT (id)
DO UPDATE SET nickname = :nickname
