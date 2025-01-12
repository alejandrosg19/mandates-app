ALTER TABLE questions
ADD COLUMN brand enum("visa", "mastercard") not null default 'visa';

ALTER TABLE domains MODIFY COLUMN brand enum("visa", "mastercard") not null;