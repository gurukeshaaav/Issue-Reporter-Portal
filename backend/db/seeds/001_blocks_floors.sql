-- Insert sample blocks
INSERT OR IGNORE INTO blocks (block_name)
VALUES
    ('Senior Block'),
    ('Junior Block'),
    ('General Block'),
    ('Sports Block');


-- Insert floors for Senior Block
INSERT OR IGNORE INTO floors (block_id, floor_name)
SELECT block_id, 'Ground Floor'
FROM blocks
WHERE block_name = 'Senior Block';

INSERT OR IGNORE INTO floors (block_id, floor_name)
SELECT block_id, 'First Floor'
FROM blocks
WHERE block_name = 'Senior Block';

INSERT OR IGNORE INTO floors (block_id, floor_name)
SELECT block_id, 'Second Floor'
FROM blocks
WHERE block_name = 'Senior Block';


-- Insert floors for Junior Block
INSERT OR IGNORE INTO floors (block_id, floor_name)
SELECT block_id, 'Ground Floor'
FROM blocks
WHERE block_name = 'Junior Block';

INSERT OR IGNORE INTO floors (block_id, floor_name)
SELECT block_id, 'First Floor'
FROM blocks
WHERE block_name = 'Junior Block';


-- Insert floors for General Block
INSERT OR IGNORE INTO floors (block_id, floor_name)
SELECT block_id, 'Ground Floor'
FROM blocks
WHERE block_name = 'General Block';

INSERT OR IGNORE INTO floors (block_id, floor_name)
SELECT block_id, 'First Floor'
FROM blocks
WHERE block_name = 'General Block';


-- Insert floors for Sports Block
INSERT OR IGNORE INTO floors (block_id, floor_name)
SELECT block_id, 'Ground Floor'
FROM blocks
WHERE block_name = 'Sports Block';
