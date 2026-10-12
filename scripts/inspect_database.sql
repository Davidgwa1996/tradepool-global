-- Safe read-only queries for Railway PostgreSQL Database View / DBeaver.
-- These tables contain demonstration data ONLY.
SELECT id, slug, name, regulated FROM categories ORDER BY sort_order LIMIT 50;
SELECT p.id, c.name AS category, p.name AS product, p.unit FROM products p JOIN categories c ON p.category_id=c.id ORDER BY c.name, p.name LIMIT 100;
SELECT reference, title, route, origin, destination, target_kes, committed_kes, min_kes, anonymous_count FROM pools ORDER BY reference;
SELECT id, reference, role, category_slug, product_slug, funding_mode, total_budget_kes, self_funds_kes, destination, created_at FROM demo_intents ORDER BY id DESC LIMIT 50;
SELECT role, COUNT(*) AS demo_interest_count FROM demo_intents GROUP BY role ORDER BY role;
