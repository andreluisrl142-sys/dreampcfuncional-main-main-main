-- SSDs extraidos do index.html
-- Compatível com MySQL 8+

CREATE TABLE IF NOT EXISTS ssd (
  id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(50) NOT NULL UNIQUE,
  name VARCHAR(140) NOT NULL,
  price DECIMAL(10,2) NOT NULL,
  power_watts INT NOT NULL,
  capacity_gb INT NOT NULL,
  pcie_gen DECIMAL(2,1) NOT NULL
);

INSERT INTO ssd (
  code, name, price, power_watts, capacity_gb, pcie_gen
) VALUES
('nvme_512_gen3', 'NVMe 512GB PCIe 3.0', 149.99, 5, 512, 3.0),
('nvme_512_gen4', 'NVMe 512GB PCIe 4.0', 129.99, 5, 512, 4.0),
('nvme_1tb_gen4', 'NVMe 1TB PCIe 4.0', 149.99, 5, 1000, 4.0),
('nvme_2tb_gen5', 'NVMe 2TB PCIe 5.0', 299.00, 10, 2000, 5.0),
('nvme_4tb_gen5', 'NVMe 4TB PCIe 5.0', 599.00, 15, 4000, 5.0);
