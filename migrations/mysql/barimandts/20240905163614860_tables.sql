CREATE TABLE IF NOT EXISTS releases (
    id bigint auto_increment primary key,
    name varchar(100) not null,
    brand varchar(100) not null,
    created_at datetime not null,
    updated_at datetime,
    deleted_at datetime
);

CREATE TABLE IF NOT EXISTS domains (
    id bigint auto_increment primary key,
    releases_id bigint not null,
    name varchar(100) not null,
    created_at datetime not null,
    updated_at datetime,
    deleted_at datetime,
    FOREIGN KEY (releases_id) REFERENCES releases(id)
);

CREATE TABLE IF NOT EXISTS questions (
    id bigint auto_increment primary key,
    name varchar(100) not null,
    question varchar(350) not null,
    prompt text not null,
    yes_or_no tinyint not null,
    created_at datetime not null,
    updated_at datetime,
    deleted_at datetime
);

CREATE TABLE IF NOT EXISTS analysis (
    id varchar(50) primary key,
    releases_id bigint not null,
    status enum("started", "finished", "failed") not null default "started",
    results json,
    updated_at datetime,
    created_at datetime not null,
    deleted_at datetime,
    FOREIGN KEY (releases_id) REFERENCES releases(id)
);
