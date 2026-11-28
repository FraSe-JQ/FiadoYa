-- purchase
SELECT id,store_id,account_id,purchased_at,financed,capitalized,grace_interest,cutoff,period_zero FROM purchases WHERE id=8;

-- items
SELECT purchase_id,product_id,product_name,quantity,cash_price,credit_price,unit_price,subtotal FROM purchase_items WHERE purchase_id=8 ORDER BY id;

-- schedule
SELECT id,number,due_date,opening,interest,principal,amount,closing,CAST(paid AS UNSIGNED) AS paid FROM payment_obligations WHERE purchase_id=8 ORDER BY number;

-- payment
SELECT id,account_id,paid_at,received,penalty,interest,principal,remaining_capital,method FROM payments WHERE id=5;

-- allocations
SELECT payment_id,obligation_id,penalty,interest,principal FROM payment_allocations WHERE payment_id=5;

-- account
SELECT id,store_id,customer_id,currency,used FROM credit_accounts WHERE id=9;

-- contracted
SELECT id,JSON_UNQUOTE(JSON_EXTRACT(terms_json,'$.compensatory.type')) AS rate_type, JSON_EXTRACT(terms_json,'$.compensatory.percent') AS rate_percent,JSON_EXTRACT(terms_json,'$.compensatory.periodDays') AS period_days,JSON_EXTRACT(terms_json,'$.compensatory.capitalizationDays') AS capitalization_days,JSON_EXTRACT(terms_json,'$.penalty.percent') AS penalty_percent FROM purchases WHERE id=8;

-- users
SELECT id,role,CAST(active AS UNSIGNED) AS active,IF(password_hash LIKE '$2%','BCrypt','Otro formato') AS password_storage FROM users ORDER BY id LIMIT 4;

-- engine
SELECT VERSION() AS mysql_version,@@default_storage_engine AS default_engine;

-- migrations
SELECT version,description,success FROM flyway_schema_history ORDER BY installed_rank;

-- foreign_keys
SELECT TABLE_NAME,COLUMN_NAME,REFERENCED_TABLE_NAME FROM information_schema.key_column_usage WHERE table_schema=DATABASE() AND REFERENCED_TABLE_NAME IS NOT NULL ORDER BY TABLE_NAME,COLUMN_NAME;

-- columns
SELECT TABLE_NAME,COLUMN_NAME,COLUMN_TYPE,IS_NULLABLE,COLUMN_KEY FROM information_schema.columns WHERE table_schema=DATABASE() ORDER BY TABLE_NAME,ORDINAL_POSITION;