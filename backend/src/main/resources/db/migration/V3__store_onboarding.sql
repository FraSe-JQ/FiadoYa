ALTER TABLE stores
  ADD COLUMN applicant_id BIGINT,
  ADD COLUMN registration_key VARCHAR(64),
  ADD COLUMN review_status VARCHAR(20) NOT NULL DEFAULT 'APPROVED',
  ADD COLUMN review_reason VARCHAR(1000),
  ADD COLUMN review_revision INT NOT NULL DEFAULT 0,
  ADD CONSTRAINT fk_store_applicant FOREIGN KEY (applicant_id) REFERENCES users(id),
  ADD CONSTRAINT uk_store_registration UNIQUE (applicant_id, registration_key),
  ADD CONSTRAINT chk_store_review_status CHECK (
    review_status IN ('PENDING', 'APPROVED', 'OBSERVED', 'REJECTED')
  ),
  ADD CONSTRAINT chk_store_review_suspension CHECK (
    review_status NOT IN ('OBSERVED', 'REJECTED') OR active = 0
  );

ALTER TABLE audit_logs
  ADD COLUMN review_revision INT,
  ADD COLUMN review_reason VARCHAR(1000),
  ADD COLUMN store_snapshot LONGTEXT;
