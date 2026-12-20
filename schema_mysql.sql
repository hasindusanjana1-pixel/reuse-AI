CREATE DATABASE IF NOT EXISTS reuse_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE reuse_ai;
CREATE TABLE IF NOT EXISTS project (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(160) NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS material (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_id INT NOT NULL,
  filename VARCHAR(255) NOT NULL,
  label VARCHAR(120) NOT NULL DEFAULT 'Unreviewed item',
  category VARCHAR(80) NOT NULL DEFAULT 'unknown',
  confidence FLOAT NULL,
  condition_note VARCHAR(500),
  confirmed BOOLEAN DEFAULT FALSE,
  CONSTRAINT fk_material_project FOREIGN KEY (project_id) REFERENCES project(id) ON DELETE CASCADE
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS idea (
  id INT AUTO_INCREMENT PRIMARY KEY,
  project_id INT NOT NULL,
  name VARCHAR(160) NOT NULL,
  description TEXT,
  difficulty VARCHAR(40),
  cost_min_lkr INT DEFAULT 0,
  cost_max_lkr INT DEFAULT 0,
  safety TEXT,
  CONSTRAINT fk_idea_project FOREIGN KEY (project_id) REFERENCES project(id) ON DELETE CASCADE
) ENGINE=InnoDB;
