-- name: fetch_user_id
SELECT user_id
FROM external_ids;


-- name: insert_external_id
-- param: user_id uuid
-- param: provider str
-- param: id uuid
INSERT INTO external_ids (user_id, provider, id)
VALUES (:user_id, :provider, :id)
