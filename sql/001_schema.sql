-- Create DB if root user runs
CREATE DATABASE IF NOT EXISTS `home_db`;
USE `home_db`;

-- 1) PROPERTY TABLE
CREATE TABLE IF NOT EXISTS property (
  id               BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_title   VARCHAR(255),
  address          VARCHAR(255),
  street_address   VARCHAR(255),
  city             VARCHAR(128),
  state            VARCHAR(32),
  zip              VARCHAR(32),
  property_type    VARCHAR(64),
  highway          VARCHAR(32),
  train            VARCHAR(32),
  tax_rate         DECIMAL(8,3),
  sqft_basement    INT,
  htw              VARCHAR(8),
  pool             VARCHAR(8),
  commercial       VARCHAR(8),
  water            VARCHAR(32),
  sewage           VARCHAR(32),
  year_built       INT,
  sqft_mu          INT,
  sqft_total       INT,
  parking          VARCHAR(64),
  bed              INT,
  bath             INT,
  basement_yes_no  VARCHAR(8),
  layout           VARCHAR(64),
  net_yield        DECIMAL(8,3),
  irr              DECIMAL(8,3),
  rent_restricted  VARCHAR(8),
  neighborhood_rating INT,
  latitude         DECIMAL(10,6),
  longitude        DECIMAL(10,6),
  subdivision      VARCHAR(128),
  school_average   DECIMAL(8,3),
  market           VARCHAR(64),
  source           VARCHAR(64)
) ENGINE=InnoDB;

-- 2) LEADS TABLE
CREATE TABLE IF NOT EXISTS leads (
  id               BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_id      BIGINT NOT NULL,
  reviewed_status  VARCHAR(64),
  most_recent_status VARCHAR(64),
  selling_reason   VARCHAR(128),
  seller_retained_broker VARCHAR(128),
  final_reviewer   VARCHAR(128),
  CONSTRAINT fk_leads_property FOREIGN KEY (property_id) REFERENCES property(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- 3) TAXES TABLE
CREATE TABLE IF NOT EXISTS taxes (
  id           BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_id  BIGINT NOT NULL,
  amount       DECIMAL(14,2),
  CONSTRAINT fk_taxes_property FOREIGN KEY (property_id) REFERENCES property(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- 4) VALUATION TABLE
CREATE TABLE IF NOT EXISTS valuation (
  id              BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_id     BIGINT NOT NULL,
  list_price      DECIMAL(14,2) NULL,
  previous_rent   DECIMAL(14,2) NULL,
  arv             DECIMAL(14,2) NULL,
  zestimate       DECIMAL(14,2) NULL,
  expected_rent   DECIMAL(14,2) NULL,
  rent_zestimate  DECIMAL(14,2) NULL,
  low_fmr         DECIMAL(14,2) NULL,
  high_fmr        DECIMAL(14,2) NULL,
  redfin_value    DECIMAL(14,2) NULL,
  CONSTRAINT fk_valuation_property FOREIGN KEY (property_id) REFERENCES property(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- 5) HOA TABLE
CREATE TABLE IF NOT EXISTS hoa (
  id          BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_id BIGINT NOT NULL,
  hoa_amount  DECIMAL(14,2) NULL,
  hoa_flag    VARCHAR(8) NULL,
  CONSTRAINT fk_hoa_property FOREIGN KEY (property_id) REFERENCES property(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- 6) REHAB TABLE
CREATE TABLE IF NOT EXISTS rehab (
  id                     BIGINT AUTO_INCREMENT PRIMARY KEY,
  property_id            BIGINT NOT NULL,
  underwriting_rehab     DECIMAL(14,2) NULL,
  rehab_calculation      DECIMAL(14,2) NULL,
  paint                  VARCHAR(8) NULL,
  flooring_flag          VARCHAR(8) NULL,
  foundation_flag        VARCHAR(8) NULL,
  roof_flag              VARCHAR(8) NULL,
  hvac_flag              VARCHAR(8) NULL,
  kitchen_flag           VARCHAR(8) NULL,
  bathroom_flag          VARCHAR(8) NULL,
  appliances_flag        VARCHAR(8) NULL,
  windows_flag           VARCHAR(8) NULL,
  landscaping_flag       VARCHAR(8) NULL,
  trashout_flag          VARCHAR(8) NULL,
  CONSTRAINT fk_rehab_property FOREIGN KEY (property_id) REFERENCES property(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- ✅ SAFE INDEX CREATION (idempotent)

-- INDEX 1: property.city/state/zip
SET @exists := (
  SELECT COUNT(*) FROM information_schema.statistics
  WHERE table_schema = DATABASE()
    AND table_name = 'property'
    AND index_name = 'idx_property_city_state_zip'
);
SET @sql := IF(@exists = 0,
  'CREATE INDEX idx_property_city_state_zip ON property(city, state, zip)',
  'SELECT 1');
PREPARE s FROM @sql; EXECUTE s; DEALLOCATE PREPARE s;

-- INDEX 2: leads.most_recent_status
SET @exists := (
  SELECT COUNT(*) FROM information_schema.statistics
  WHERE table_schema = DATABASE()
    AND table_name = 'leads'
    AND index_name = 'idx_leads_status'
);
SET @sql := IF(@exists = 0,
  'CREATE INDEX idx_leads_status ON leads(most_recent_status)',
  'SELECT 1');
PREPARE s2 FROM @sql; EXECUTE s2; DEALLOCATE PREPARE s2;
