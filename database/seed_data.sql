DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL,
    signup_date DATE NOT NULL
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    price REAL NOT NULL
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    order_date DATE NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers (id),
    FOREIGN KEY (product_id) REFERENCES products (id)
);

CREATE TABLE payments (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL,
    payment_method TEXT NOT NULL,
    amount REAL NOT NULL,
    payment_date DATE NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders (id)
);

INSERT INTO customers (id, name, city, signup_date) VALUES
(1, 'Aarav Sharma', 'Mumbai', '2025-01-10'),
(2, 'Priya Nair', 'Delhi', '2025-02-18'),
(3, 'Rohan Mehta', 'Bengaluru', '2025-03-05'),
(4, 'Sneha Kapoor', 'Pune', '2025-03-21'),
(5, 'Ishita Rao', 'Hyderabad', '2025-04-11'),
(6, 'Kabir Singh', 'Chennai', '2025-05-02'),
(7, 'Meera Joshi', 'Mumbai', '2025-05-19'),
(8, 'Arjun Verma', 'Delhi', '2025-06-14'),
(9, 'Neha Iyer', 'Bengaluru', '2025-07-01'),
(10, 'Rahul Bhat', 'Pune', '2025-07-25'),
(11, 'Ananya Das', 'Kolkata', '2025-08-08'),
(12, 'Vikram Gill', 'Jaipur', '2025-08-30');

INSERT INTO products (id, name, category, price) VALUES
(1, 'CloudDesk Pro', 'Software', 149.00),
(2, 'Insight BI', 'Analytics', 229.00),
(3, 'SalesPilot CRM', 'Software', 179.00),
(4, 'MarketPulse', 'Marketing', 99.00),
(5, 'InventoryFlow', 'Operations', 139.00),
(6, 'SupportSphere', 'Customer Success', 119.00),
(7, 'FinanceTrack', 'Finance', 199.00),
(8, 'HR Harmony', 'HR', 89.00);

INSERT INTO orders (id, customer_id, product_id, quantity, order_date) VALUES
(1, 1, 1, 2, '2026-01-05'),
(2, 2, 2, 1, '2026-01-09'),
(3, 3, 3, 3, '2026-01-15'),
(4, 4, 4, 4, '2026-01-19'),
(5, 5, 5, 2, '2026-01-27'),
(6, 6, 6, 3, '2026-02-03'),
(7, 7, 1, 1, '2026-02-08'),
(8, 8, 2, 2, '2026-02-12'),
(9, 9, 7, 1, '2026-02-16'),
(10, 10, 8, 5, '2026-02-22'),
(11, 11, 3, 2, '2026-02-28'),
(12, 12, 4, 3, '2026-03-03'),
(13, 1, 5, 1, '2026-03-05'),
(14, 2, 6, 2, '2026-03-07'),
(15, 3, 2, 1, '2026-03-09'),
(16, 4, 7, 2, '2026-03-11'),
(17, 5, 1, 4, '2026-02-05'),
(18, 6, 3, 1, '2026-02-10'),
(19, 7, 4, 2, '2026-02-18'),
(20, 8, 5, 3, '2026-02-26'),
(21, 9, 6, 2, '2026-03-01'),
(22, 10, 2, 3, '2026-03-04'),
(23, 11, 7, 1, '2026-03-06'),
(24, 12, 1, 2, '2026-03-08'),
(25, 2, 3, 2, '2026-02-14'),
(26, 4, 2, 2, '2026-02-20'),
(27, 6, 1, 3, '2026-02-24'),
(28, 8, 4, 1, '2026-03-10'),
(29, 10, 5, 2, '2026-03-12'),
(30, 12, 6, 1, '2026-03-13');

INSERT INTO payments (id, order_id, payment_method, amount, payment_date) VALUES
(1, 1, 'Credit Card', 298.00, '2026-01-05'),
(2, 2, 'UPI', 229.00, '2026-01-09'),
(3, 3, 'Bank Transfer', 537.00, '2026-01-15'),
(4, 4, 'Credit Card', 396.00, '2026-01-19'),
(5, 5, 'UPI', 278.00, '2026-01-27'),
(6, 6, 'Debit Card', 357.00, '2026-02-03'),
(7, 7, 'Credit Card', 149.00, '2026-02-08'),
(8, 8, 'UPI', 458.00, '2026-02-12'),
(9, 9, 'Bank Transfer', 199.00, '2026-02-16'),
(10, 10, 'Debit Card', 445.00, '2026-02-22'),
(11, 11, 'Credit Card', 358.00, '2026-02-28'),
(12, 12, 'UPI', 297.00, '2026-03-03'),
(13, 13, 'Bank Transfer', 139.00, '2026-03-05'),
(14, 14, 'Credit Card', 238.00, '2026-03-07'),
(15, 15, 'UPI', 229.00, '2026-03-09'),
(16, 16, 'Debit Card', 398.00, '2026-03-11'),
(17, 17, 'Credit Card', 596.00, '2026-02-05'),
(18, 18, 'UPI', 179.00, '2026-02-10'),
(19, 19, 'Wallet', 198.00, '2026-02-18'),
(20, 20, 'Bank Transfer', 417.00, '2026-02-26'),
(21, 21, 'Credit Card', 238.00, '2026-03-01'),
(22, 22, 'UPI', 687.00, '2026-03-04'),
(23, 23, 'Wallet', 199.00, '2026-03-06'),
(24, 24, 'Credit Card', 298.00, '2026-03-08'),
(25, 25, 'UPI', 358.00, '2026-02-14'),
(26, 26, 'Debit Card', 458.00, '2026-02-20'),
(27, 27, 'Bank Transfer', 447.00, '2026-02-24'),
(28, 28, 'Wallet', 99.00, '2026-03-10'),
(29, 29, 'Credit Card', 278.00, '2026-03-12'),
(30, 30, 'UPI', 119.00, '2026-03-13');
