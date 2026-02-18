-- ═══════════════════════════════════════════════════════════════════
-- MindScan — MySQL Database Setup Script
-- Run: mysql -u root -p < scripts/setup_db.sql
-- ═══════════════════════════════════════════════════════════════════

CREATE DATABASE IF NOT EXISTS depression_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'mindscan_user'@'localhost'
  IDENTIFIED BY 'SecurePassword123!';

GRANT ALL PRIVILEGES ON depression_db.* TO 'mindscan_user'@'localhost';

FLUSH PRIVILEGES;

SELECT 'Database and user created successfully.' AS status;
