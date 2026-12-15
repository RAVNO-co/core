-- name: fetch_user_id
SELECT user_id
FROM external_ids;


-- name: insert
INSERT INTO external_ids (user_id, provider, id)
VALUES (:user_id, :provider, :id)
