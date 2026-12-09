-- Migration 016: Add IGCSE Block and its locations.
-- Safe to re-run: existing matching records are not duplicated.

-- 1. Create IGCSE Block.
INSERT INTO blocks (block_name, sort_order)
SELECT 'IGCSE Block', 5
WHERE NOT EXISTS (
    SELECT 1 FROM blocks WHERE block_name = 'IGCSE Block'
);

-- 2. Create four floors.
INSERT INTO floors (block_id, floor_name, sort_order)
SELECT b.block_id, f.floor_name, f.sort_order
FROM blocks b
CROSS JOIN (
    SELECT 'Ground Floor' AS floor_name, 1 AS sort_order
    UNION ALL SELECT 'First Floor', 2
    UNION ALL SELECT 'Second Floor', 3
    UNION ALL SELECT 'Third Floor', 4
) f
WHERE b.block_name = 'IGCSE Block'
AND NOT EXISTS (
    SELECT 1
    FROM floors existing
    WHERE existing.block_id = b.block_id
      AND existing.floor_name = f.floor_name
);

-- 3. Ground Floor venues (18).
INSERT INTO venues (floor_id, venue_name, sort_order)
SELECT f.floor_id, v.venue_name, v.sort_order
FROM floors f
JOIN blocks b ON b.block_id = f.block_id
CROSS JOIN (
    SELECT 'DEPUTY HEAD ROOM' AS venue_name, 1 AS sort_order
    UNION ALL SELECT 'CONFERENCE ROOM', 2
    UNION ALL SELECT 'COUNSELLOR ROOM', 3
    UNION ALL SELECT 'INFIRMARY', 4
    UNION ALL SELECT 'RECEPTION', 5
    UNION ALL SELECT 'ADMISSION ROOM', 6
    UNION ALL SELECT 'ART ROOM', 7
    UNION ALL SELECT 'CLASSROOM', 8
    UNION ALL SELECT 'STAFF ROOM', 9
    UNION ALL SELECT 'LIBRARY', 10
    UNION ALL SELECT 'LANGUAGE ROOM', 11
    UNION ALL SELECT 'CO ORDINATOR ROOM', 12
    UNION ALL SELECT 'ASSEMBLY HALL', 13
    UNION ALL SELECT 'LAWN', 14
    UNION ALL SELECT 'BOYS RESTROOM', 15
    UNION ALL SELECT 'GIRLS RESTROOM', 16
    UNION ALL SELECT 'STAFF RESTROOM', 17
    UNION ALL SELECT 'PARENT RESTROOM', 18
) v
WHERE b.block_name = 'IGCSE Block'
  AND f.floor_name = 'Ground Floor'
  AND NOT EXISTS (
      SELECT 1 FROM venues existing
      WHERE existing.floor_id = f.floor_id
        AND existing.venue_name = v.venue_name
  );

-- 4. First Floor venues (9).
INSERT INTO venues (floor_id, venue_name, sort_order)
SELECT f.floor_id, v.venue_name, v.sort_order
FROM floors f
JOIN blocks b ON b.block_id = f.block_id
CROSS JOIN (
    SELECT 'CLASSROOM' AS venue_name, 1 AS sort_order
    UNION ALL SELECT 'COMPOSITE LAB', 2
    UNION ALL SELECT 'COMPUTER LAB', 3
    UNION ALL SELECT 'STAFF ROOM', 4
    UNION ALL SELECT 'EXAM CELL', 5
    UNION ALL SELECT 'STUDENT LAUNGE', 6
    UNION ALL SELECT 'BOYS RESTROOM', 7
    UNION ALL SELECT 'GIRLS RESTROOM', 8
    UNION ALL SELECT 'STAFF RESTROOM', 9
) v
WHERE b.block_name = 'IGCSE Block'
  AND f.floor_name = 'First Floor'
  AND NOT EXISTS (
      SELECT 1 FROM venues existing
      WHERE existing.floor_id = f.floor_id
        AND existing.venue_name = v.venue_name
  );

-- 5. Second Floor venues (8).
INSERT INTO venues (floor_id, venue_name, sort_order)
SELECT f.floor_id, v.venue_name, v.sort_order
FROM floors f
JOIN blocks b ON b.block_id = f.block_id
CROSS JOIN (
    SELECT 'STAFF ROOM' AS venue_name, 1 AS sort_order
    UNION ALL SELECT 'CLASSROOM', 2
    UNION ALL SELECT 'STUDENT LAUNGE', 3
    UNION ALL SELECT 'PHOTOCOPY ROOM', 4
    UNION ALL SELECT 'LANGUAGE ROOM', 5
    UNION ALL SELECT 'BOYS RESTROOM', 6
    UNION ALL SELECT 'GIRLS RESTROOM', 7
    UNION ALL SELECT 'STAFF RESTROOM', 8
) v
WHERE b.block_name = 'IGCSE Block'
  AND f.floor_name = 'Second Floor'
  AND NOT EXISTS (
      SELECT 1 FROM venues existing
      WHERE existing.floor_id = f.floor_id
        AND existing.venue_name = v.venue_name
  );

-- 6. Third Floor venues (10).
INSERT INTO venues (floor_id, venue_name, sort_order)
SELECT f.floor_id, v.venue_name, v.sort_order
FROM floors f
JOIN blocks b ON b.block_id = f.block_id
CROSS JOIN (
    SELECT 'D & T ROOM' AS venue_name, 1 AS sort_order
    UNION ALL SELECT 'PHYSICS LAB', 2
    UNION ALL SELECT 'BIOLOGY LAB', 3
    UNION ALL SELECT 'CLASSROOM', 4
    UNION ALL SELECT 'STAFF ROOM', 5
    UNION ALL SELECT 'SOR ROOM', 6
    UNION ALL SELECT 'HEAD OF SCHOOL ROOM', 7
    UNION ALL SELECT 'BOYS RESTROOM', 8
    UNION ALL SELECT 'GIRLS RESTROOM', 9
    UNION ALL SELECT 'STAFF RESTROOM', 10
) v
WHERE b.block_name = 'IGCSE Block'
  AND f.floor_name = 'Third Floor'
  AND NOT EXISTS (
      SELECT 1 FROM venues existing
      WHERE existing.floor_id = f.floor_id
        AND existing.venue_name = v.venue_name
  );
