-- Echoes of the Unsaid — MySQL schema
-- Run this manually, or simply start the FastAPI app once with a MySQL
-- server available: SQLAlchemy will create these tables automatically
-- via Base.metadata.create_all(). This file is provided for manual setup,
-- review, and for use with tools like MySQL Workbench.

CREATE DATABASE IF NOT EXISTS echoes_of_the_unsaid
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE echoes_of_the_unsaid;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_users_email (email)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS conversations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  title VARCHAR(255) NOT NULL,
  source VARCHAR(50) NOT NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'uploaded',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_conversations_user (user_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS participants (
  id INT AUTO_INCREMENT PRIMARY KEY,
  conversation_id INT NOT NULL,
  name VARCHAR(120) NOT NULL,
  FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
  INDEX idx_participants_conversation (conversation_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  conversation_id INT NOT NULL,
  participant_id INT,
  message_text TEXT NOT NULL,
  timestamp DATETIME NULL,
  message_index INT NOT NULL,
  reply_to_message_id INT NULL,
  FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
  FOREIGN KEY (participant_id) REFERENCES participants(id) ON DELETE SET NULL,
  FOREIGN KEY (reply_to_message_id) REFERENCES messages(id) ON DELETE SET NULL,
  INDEX idx_messages_conversation (conversation_id),
  INDEX idx_messages_participant (participant_id),
  INDEX idx_messages_index (conversation_id, message_index)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS conversation_segments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  conversation_id INT NOT NULL,
  start_message_id INT,
  end_message_id INT,
  topic VARCHAR(255),
  segment_index INT NOT NULL DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
  FOREIGN KEY (start_message_id) REFERENCES messages(id) ON DELETE SET NULL,
  FOREIGN KEY (end_message_id) REFERENCES messages(id) ON DELETE SET NULL,
  INDEX idx_segments_conversation (conversation_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS linguistic_signals (
  id INT AUTO_INCREMENT PRIMARY KEY,
  segment_id INT NOT NULL,
  message_id INT NOT NULL,
  signal_type VARCHAR(60) NOT NULL,
  explanation TEXT NOT NULL,
  confidence FLOAT NOT NULL DEFAULT 0.5,
  FOREIGN KEY (segment_id) REFERENCES conversation_segments(id) ON DELETE CASCADE,
  FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE,
  INDEX idx_signals_segment (segment_id),
  INDEX idx_signals_type (signal_type)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS emotional_analysis (
  id INT AUTO_INCREMENT PRIMARY KEY,
  segment_id INT NOT NULL,
  emotional_state VARCHAR(40) NOT NULL,
  confidence FLOAT NOT NULL DEFAULT 0.5,
  explanation TEXT,
  FOREIGN KEY (segment_id) REFERENCES conversation_segments(id) ON DELETE CASCADE,
  INDEX idx_emotion_segment (segment_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS hypotheses (
  id INT AUTO_INCREMENT PRIMARY KEY,
  segment_id INT NOT NULL,
  label VARCHAR(120) NOT NULL,
  interpretation TEXT NOT NULL,
  confidence VARCHAR(20) NOT NULL DEFAULT 'low',
  alternative_explanation TEXT,
  contradicting_evidence TEXT,
  FOREIGN KEY (segment_id) REFERENCES conversation_segments(id) ON DELETE CASCADE,
  INDEX idx_hypotheses_segment (segment_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS evidence (
  id INT AUTO_INCREMENT PRIMARY KEY,
  hypothesis_id INT NOT NULL,
  message_id INT NOT NULL,
  evidence_type VARCHAR(60) NOT NULL,
  explanation TEXT NOT NULL,
  FOREIGN KEY (hypothesis_id) REFERENCES hypotheses(id) ON DELETE CASCADE,
  FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE,
  INDEX idx_evidence_hypothesis (hypothesis_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS audit_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  action VARCHAR(100) NOT NULL,
  status VARCHAR(20) NOT NULL,
  details TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_audit_user (user_id)
) ENGINE=InnoDB;
