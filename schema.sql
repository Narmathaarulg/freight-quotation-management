-- Freight Pricing & Quotation prototype. All data is sample data.
CREATE DATABASE freight_db;
USE freight_db;

CREATE TABLE freight_rates (
  id INT AUTO_INCREMENT PRIMARY KEY,
  origin VARCHAR(50) NOT NULL,
  destination VARCHAR(50) NOT NULL,
  container_type VARCHAR(10) NOT NULL,
  base_rate DECIMAL(10,2) NOT NULL,
  fuel_surcharge DECIMAL(10,2) NOT NULL,
  thc DECIMAL(10,2) NOT NULL,
  valid_from DATE NOT NULL,
  valid_to DATE NOT NULL,
  cost_price DECIMAL(10,2) NOT NULL
);

CREATE TABLE quotations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_name VARCHAR(100) NOT NULL,
  rate_id INT NOT NULL,
  shipping_date DATE NOT NULL,
  discount_percent DECIMAL(5,2) NOT NULL DEFAULT 0,
  total DECIMAL(10,2) NOT NULL,
  status VARCHAR(20) NOT NULL,
  base_rate DECIMAL(10,2),
  fuel_surcharge DECIMAL(10,2),
  thc DECIMAL(10,2),
  FOREIGN KEY (rate_id) REFERENCES freight_rates(id),
  CHECK (discount_percent BETWEEN 0 AND 100)
);

CREATE TABLE enquiries (
  id INT AUTO_INCREMENT PRIMARY KEY,
  origin VARCHAR(50) NOT NULL,
  destination VARCHAR(50) NOT NULL,
  mode VARCHAR(10) NOT NULL DEFAULT 'Sea',
  container_type VARCHAR(10) NOT NULL,
  shipping_date DATE NOT NULL,
  status VARCHAR(30) NOT NULL
);

INSERT INTO freight_rates
(origin, destination, container_type, base_rate, fuel_surcharge, thc, valid_from, valid_to, cost_price)
VALUES
('Chennai','Singapore','20FT',450,80,120,'2026-11-01','2026-11-30',560),
('Chennai','Singapore','20FT',500,80,120,'2027-01-01','2027-01-31',600),
('Chennai','Singapore','40FT',900,150,200,'2027-01-01','2027-01-31',1050),
('Chennai','Dubai','20FT',600,90,130,'2027-01-01','2027-01-31',700);