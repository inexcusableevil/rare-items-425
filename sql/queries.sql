-- name: categories
SELECT id, name FROM categories ORDER BY name;

-- name: users
SELECT id, name, email FROM users ORDER BY name, id;

-- name: items
SELECT i.id, i.title, i.description, i.price, c.name AS category
FROM items AS i
JOIN categories AS c ON c.id = i.category_id
ORDER BY i.price, i.id;

-- name: item
SELECT i.id, i.title, i.description, i.price, c.name AS category
FROM items AS i
JOIN categories AS c ON c.id = i.category_id
WHERE i.id = :id;

-- name: search_items
SELECT i.id, i.title, i.description, i.price, c.name AS category
FROM items AS i
JOIN categories AS c ON c.id = i.category_id
WHERE (:q = '' OR instr(casefold(i.title), casefold(:q)) > 0
              OR instr(casefold(i.description), casefold(:q)) > 0)
  AND (:category IS NULL OR i.category_id = :category)
  AND (:max_price IS NULL OR i.price <= :max_price)
ORDER BY i.price, i.id;

-- name: requests
SELECT r.*, u.name AS user, c.name AS category
FROM requests AS r
JOIN users AS u ON u.id = r.user_id
LEFT JOIN categories AS c ON c.id = r.category_id
ORDER BY r.created_on DESC, r.id DESC;

-- name: request
SELECT r.*, u.name AS user, c.name AS category
FROM requests AS r
JOIN users AS u ON u.id = r.user_id
LEFT JOIN categories AS c ON c.id = r.category_id
WHERE r.id = :id;

-- name: active_requests_by_user
SELECT id, query, created_on
FROM requests
WHERE status = 'active' AND user_id = :user_id
ORDER BY created_on DESC, id DESC;

-- name: item_count
SELECT COUNT(*) AS total FROM items;

-- name: request_count
SELECT COUNT(*) AS total FROM requests;

-- name: category_counts
SELECT c.name, COUNT(i.id) AS total
FROM categories AS c
LEFT JOIN items AS i ON i.category_id = c.id
GROUP BY c.id, c.name
ORDER BY total DESC, c.name;

-- name: status_counts
SELECT status, COUNT(*) AS total FROM requests GROUP BY status ORDER BY status;

-- name: price_range
SELECT MIN(price) AS minimum, MAX(price) AS maximum FROM items;
