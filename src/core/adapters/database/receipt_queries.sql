-- name: select_receipt
SELECT
    receipts.id,
    receipts.title,
    receipts.created_at,
    (
        SELECT participants.user_id
        FROM participants
        WHERE participants.receipt_id = receipts.id AND participants.is_owner
    ) AS owner_id,
    (
        SELECT array_agg(participants.user_id)
        FROM participants
        WHERE participants.receipt_id = receipts.id
    ) AS participant_ids,
    (
        SELECT
            array_agg(
                jsonb_build_object(
                    'id', line_items.id,
                    'name', line_items.name,
                    -- psycopg maps numeric values to float
                    'unit_price', line_items.unit_price::TEXT,
                    'total_amount', line_items.total_amount::TEXT,
                    'assignments', (
                        SELECT
                            jsonb_agg(
                                jsonb_build_object(
                                    'user_id', assignments.user_id,
                                    'kind', assignments.kind,
                                    'amount', assignments.amount::TEXT
                                )
                            )
                        FROM assignments
                        WHERE assignments.line_item_id = line_items.id
                    )
                )
            )
        FROM line_items
        WHERE line_items.receipt_id = receipts.id
    ) AS line_items
FROM receipts
ORDER BY receipts.id;


-- name: select_participant_receipt_ids
-- param: participant_ids list[uuid]
SELECT DISTINCT receipts.id
FROM receipts
INNER JOIN participants on participants.receipt_id = receipts.id
WHERE participants.user_id = ANY(:participant_ids);


-- name: upsert_receipt
-- param: id uuid
-- param: title str
-- param: created_at datetime
INSERT INTO receipts (id, title, created_at)
VALUES (:id, :title, :created_at)
ON CONFLICT (id)
DO UPDATE SET title = :title;


-- name: merge_participants
-- param: receipt_id uuid
-- param: participants
MERGE INTO participants
USING (
    SELECT
        user_id,
        is_owner
    FROM jsonb_to_recordset(:participants)
        AS item (
            user_id UUID,
            is_owner BOOLEAN
        )

) AS src
    ON (
        participants.receipt_id = :receipt_id
        AND participants.user_id = src.user_id
    )
WHEN MATCHED THEN
    UPDATE SET is_owner = src.is_owner
WHEN NOT MATCHED BY TARGET THEN
    INSERT (receipt_id, user_id, is_owner)
    VALUES (:receipt_id, src.user_id, src.is_owner)
WHEN NOT MATCHED BY SOURCE
AND participants.receipt_id = :receipt_id
THEN
    DELETE;


-- name: merge_line_items
-- param: receipt_id uuid
-- param: line_items
MERGE INTO line_items
USING (
    SELECT
        id,
        name,
        unit_price,
        total_amount
    FROM jsonb_to_recordset(:line_items)
        AS item (
            id UUID,
            name TEXT,
            unit_price NUMERIC,
            total_amount NUMERIC
        )
) AS src
    ON (
        line_items.id = src.id
        AND line_items.receipt_id = :receipt_id
    )
WHEN MATCHED THEN
    UPDATE SET
        name = src.name,
        unit_price = src.unit_price,
        total_amount = src.total_amount
WHEN NOT MATCHED BY TARGET THEN
    INSERT (id, receipt_id, name, unit_price, total_amount)
    VALUES (
        src.id,
        :receipt_id,
        src.name,
        src.unit_price,
        src.total_amount
    )
WHEN NOT MATCHED BY SOURCE
AND line_items.receipt_id = :receipt_id
THEN
    DELETE;

-- name: merge_assignments
-- param: line_items_ids list[uuid] Used to delete assignments from empty items
-- param: assignments
MERGE INTO assignments
USING (
    SELECT
        line_item_id,
        user_id,
        kind,
        amount
    FROM jsonb_to_recordset(:assignments)
        AS item (
            line_item_id UUID,
            user_id UUID,
            kind ASSIGNMENT_KIND,
            amount NUMERIC
        )
) AS src
    ON (
        assignments.line_item_id = src.line_item_id
        AND assignments.user_id = src.user_id
        AND assignments.kind = src.kind
    )
WHEN MATCHED THEN
    UPDATE SET
        amount = src.amount
WHEN NOT MATCHED BY TARGET THEN
    INSERT (line_item_id, user_id, kind, amount)
    VALUES (
        src.line_item_id,
        src.user_id,
        src.kind,
        src.amount
    )
WHEN NOT MATCHED BY SOURCE
AND assignments.line_item_id = any(:line_items_ids)
THEN
    DELETE;
