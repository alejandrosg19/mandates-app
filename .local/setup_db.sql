CREATE TABLE releases (
  id bigint auto_increment primary key
  , name varchar(100) not null
  , created_at datetime not null
  , updated_at datetime
  , deleted_at datetime
);

CREATE TABLE domains (
  id bigint auto_increment primary key
  , releases_id bigint not null
  , name varchar(100) not null
  , brand enum("visa", "mastercard") not null
  , created_at datetime not null
  , updated_at datetime
  , deleted_at datetime
  , FOREIGN KEY (releases_id) REFERENCES releases(id)
);

CREATE TABLE questions (
  id bigint auto_increment primary key
  , brand enum("visa", "mastercard") not null
  , name varchar(100) not null
  , question varchar(1000) not null
  , prompt text not null
  , yes_or_no tinyint not null
  , created_at datetime not null
  , updated_at datetime
  , deleted_at datetime
);

CREATE TABLE analyses (
  id varchar(50) primary key
  , releases_id bigint not null
  , status enum("started", "finished", "failed") not null default "started"
  , results json
  , updated_at datetime
  , created_at datetime not null
  , deleted_at datetime
  , FOREIGN KEY (releases_id) REFERENCES releases(id)
);

CREATE TABLE mandates (
  id VARCHAR(255) PRIMARY KEY,
  brand VARCHAR(255) NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  file_url VARCHAR(255) NOT NULL,
  file_content TEXT NOT NULL,
  created_at DATETIME NOT NULL,
  updated_at DATETIME,
  last_analyzed_at DATETIME NOT NULL,
  release_id VARCHAR(36),
  INDEX idx_brand (brand),
  INDEX idx_release_id (release_id)
);

CREATE TABLE conversations (
  id VARCHAR(36) PRIMARY KEY,
  mandate_id VARCHAR(255) NOT NULL,
  user_id VARCHAR(255) NOT NULL,
  created_at DATETIME NOT NULL,
  updated_at DATETIME,
  INDEX idx_mandate_id (mandate_id),
  INDEX idx_user_id (user_id),
  INDEX idx_updated_at (updated_at),
  FOREIGN KEY (mandate_id) REFERENCES mandates(id)
);

CREATE TABLE conversation_messages (
  id VARCHAR(36) PRIMARY KEY,
  conversation_id VARCHAR(36) NOT NULL,
  role VARCHAR(10) NOT NULL,
  content TEXT NOT NULL,
  created_at DATETIME NOT NULL,
  FOREIGN KEY (conversation_id) REFERENCES conversations(id),
  INDEX idx_conversation_id (conversation_id)
);