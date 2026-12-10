-- Data quality checks for the telco database.
-- Run each check on its own in pgAdmin (select it, then F5).

-- Check 1: customers with no total_charges
SELECT customer_id, tenure_months, monthly_charges, total_charges
FROM customers
WHERE total_charges IS NULL;

-- Finding: 11 customers, all with tenure 0 (new, not billed yet). Expected, not an error.

-- Check 2: bills for customers who don't exist
SELECT b.bill_id, b.customer_id, b.bill_month, b.amount
FROM billing b
LEFT JOIN customers c ON c.customer_id = b.customer_id
WHERE c.customer_id IS NULL;

-- Finding: 10 bills (all Dec 2024) for customer IDs not in the customers table. Should be removed.

-- Check 3: customers billed more than once for the same month
SELECT customer_id, bill_month, COUNT(*) AS times_billed
FROM billing
GROUP BY customer_id, bill_month
HAVING COUNT(*) > 1
ORDER BY customer_id;

-- Finding: 20 customer-months billed twice (2019-2024). Duplicates should be removed.

-- Check 4: bills with no amount
SELECT bill_id, customer_id, bill_month, amount
FROM billing
WHERE amount IS NULL;

-- Finding: 8 bills with no amount. The correct amount is the customer's monthly_charges.

-- Check 5: bills where the amount doesn't match the customer's monthly charge
SELECT b.bill_id, b.customer_id, b.bill_month,
       c.monthly_charges, b.amount,
       b.amount - c.monthly_charges AS difference
FROM billing b
JOIN customers c ON c.customer_id = b.customer_id
WHERE b.amount <> c.monthly_charges
ORDER BY difference DESC;

-- Finding: 15 bills overcharged by 5 to 20 compared with the customer's monthly charge.