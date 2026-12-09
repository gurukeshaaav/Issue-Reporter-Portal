-- Senior Block venues

INSERT OR IGNORE INTO venues (floor_id, venue_name)
SELECT floor_id, 'Computer Lab'
FROM floors
JOIN blocks USING (block_id)
WHERE block_name = 'Senior Block'
AND floor_name = 'Ground Floor';

INSERT OR IGNORE INTO venues (floor_id, venue_name)
SELECT floor_id, 'Physics Lab'
FROM floors
JOIN blocks USING (block_id)
WHERE block_name = 'Senior Block'
AND floor_name = 'First Floor';

INSERT OR IGNORE INTO venues (floor_id, venue_name)
SELECT floor_id, 'Classroom 101'
FROM floors
JOIN blocks USING (block_id)
WHERE block_name = 'Senior Block'
AND floor_name = 'First Floor';


-- Junior Block venues

INSERT OR IGNORE INTO venues (floor_id, venue_name)
SELECT floor_id, 'Classroom 201'
FROM floors
JOIN blocks USING (block_id)
WHERE block_name = 'Junior Block'
AND floor_name = 'Ground Floor';

INSERT OR IGNORE INTO venues (floor_id, venue_name)
SELECT floor_id, 'Library'
FROM floors
JOIN blocks USING (block_id)
WHERE block_name = 'Junior Block'
AND floor_name = 'First Floor';


-- General Block venues

INSERT OR IGNORE INTO venues (floor_id, venue_name)
SELECT floor_id, 'Staff Room'
FROM floors
JOIN blocks USING (block_id)
WHERE block_name = 'General Block'
AND floor_name = 'Ground Floor';

INSERT OR IGNORE INTO venues (floor_id, venue_name)
SELECT floor_id, 'Conference Hall'
FROM floors
JOIN blocks USING (block_id)
WHERE block_name = 'General Block'
AND floor_name = 'First Floor';


-- Sports Block venues

INSERT OR IGNORE INTO venues (floor_id, venue_name)
SELECT floor_id, 'Indoor Sports Hall'
FROM floors
JOIN blocks USING (block_id)
WHERE block_name = 'Sports Block'
AND floor_name = 'Ground Floor';