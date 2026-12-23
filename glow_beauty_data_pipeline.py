# Databricks notebook source
# MAGIC %md
# MAGIC **CREATING OUR SCHEMAS**

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE SCHEMA IF NOT EXISTS glow_beauty.bronze;
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS glow_beauty.silver;
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS glow_beauty.gold;

# COMMAND ----------

# MAGIC %sql
# MAGIC DROP TABLE IF EXISTS glow_beauty.silver.fact_customer_visits;

# COMMAND ----------

# MAGIC %md
# MAGIC **DATA LOADING**

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM glow_beauty.bronze.employees
# MAGIC LIMIT 10;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM glow_beauty.bronze.customer_visits
# MAGIC LIMIT 5;

# COMMAND ----------

# MAGIC %md
# MAGIC **EDA**

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE TABLE glow_beauty.bronze.employees;

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE TABLE glow_beauty.bronze.customer_visits;

# COMMAND ----------

# MAGIC %md
# MAGIC Checking for nulls

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC COUNT(*) AS total_rows,
# MAGIC SUM(CASE WHEN EmployeeID IS NULL THEN 1 ELSE 0 END) AS missing_employee_id,
# MAGIC SUM(CASE WHEN EmployeeName IS NULL THEN 1 ELSE 0 END) AS missing_employee_name
# MAGIC FROM glow_beauty.bronze.employees;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC COUNT(*) AS total_rows,
# MAGIC SUM(CASE WHEN VisitID IS NULL THEN 1 ELSE 0 END) AS missing_id,
# MAGIC SUM(CASE WHEN CustomerName IS NULL THEN 1 ELSE 0 END) AS missing_name
# MAGIC FROM glow_beauty.bronze.customer_visits;

# COMMAND ----------

# MAGIC %md
# MAGIC **CREATING OUR TABLES**

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE glow_beauty.silver.location AS
# MAGIC SELECT
# MAGIC     CONCAT('L', LPAD(
# MAGIC         ROW_NUMBER() OVER (ORDER BY County, Location), 3, '0'
# MAGIC     )) AS LocationID,
# MAGIC     TRIM(County) AS County,
# MAGIC     TRIM(Location) AS Location
# MAGIC FROM (
# MAGIC     SELECT DISTINCT
# MAGIC         County,
# MAGIC         Location
# MAGIC     FROM glow_beauty.bronze.customer_visits
# MAGIC     WHERE County IS NOT NULL
# MAGIC     AND Location IS NOT NULL);

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE glow_beauty.silver.services AS
# MAGIC SELECT
# MAGIC     CONCAT('S', LPAD(
# MAGIC         ROW_NUMBER() OVER (ORDER BY ServiceName), 3, '0'
# MAGIC     )) AS ServiceID,
# MAGIC     Category,
# MAGIC     ServiceName
# MAGIC FROM (
# MAGIC     SELECT DISTINCT
# MAGIC         TRIM(ServiceCategory) AS Category,
# MAGIC         TRIM(ServiceOffered) AS ServiceName
# MAGIC     FROM glow_beauty.bronze.employees);

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.silver.employees AS
# MAGIC SELECT 
# MAGIC     CAST(e.EmployeeID AS STRING) EmployeeID,
# MAGIC     s.ServiceID,
# MAGIC     TRIM(e.EmployeeName) AS EmployeeName,
# MAGIC     CAST(e.LeaveDaysTaken_2026 AS INT) AS LeaveDaysTaken,
# MAGIC     CAST(e.PhoneNumber AS STRING) AS PhoneNumber,
# MAGIC     TO_DATE(e.DateStartedWorking) AS StartDate
# MAGIC FROM glow_beauty.bronze.employees e
# MAGIC LEFT JOIN glow_beauty.silver.services s
# MAGIC     ON TRIM(e.ServiceOffered) = s.ServiceName
# MAGIC     AND TRIM(e.ServiceCategory) = s.Category;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.silver.customer_visits AS
# MAGIC SELECT
# MAGIC     v.VisitID,
# MAGIC     v.CustomerID,
# MAGIC     c.LocationID,
# MAGIC     v.EmployeeID,
# MAGIC     s.ServiceID,
# MAGIC     d.DateID,
# MAGIC     CAST(v.ServiceAmount AS DECIMAL(10,2)) AS ServiceAmount,
# MAGIC     CAST(v.Rating AS INT) AS Rating
# MAGIC FROM glow_beauty.bronze.customer_visits v
# MAGIC LEFT JOIN glow_beauty.silver.customers c
# MAGIC     ON v.CustomerID = c.CustomerID
# MAGIC LEFT JOIN glow_beauty.silver.services s
# MAGIC     ON TRIM(v.ServiceCategory) = s.Category
# MAGIC     AND TRIM(v.ServiceName) = s.ServiceName
# MAGIC LEFT JOIN glow_beauty.silver.datedim d
# MAGIC     ON TO_DATE(v.VisitDate) = d.VisitDate;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.silver.datedim AS 
# MAGIC SELECT DISTINCT
# MAGIC     CAST(DATE_FORMAT(VisitDate, 'yyyyMMdd') AS INT) AS DateID,
# MAGIC     VisitDate,
# MAGIC     DAY(VisitDate) AS Day,
# MAGIC     MONTH(VisitDate) AS Month,
# MAGIC     YEAR(VisitDate) AS Year
# MAGIC FROM glow_beauty.bronze.customer_visits
# MAGIC WHERE VisitDate is NOT NULL;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.silver.customers AS
# MAGIC WITH customer_latest AS (
# MAGIC     SELECT
# MAGIC         CustomerID,
# MAGIC         CustomerName,
# MAGIC         County,
# MAGIC         Location,
# MAGIC         CAST(PhoneNumber AS STRING) AS PhoneNumber,
# MAGIC         ROW_NUMBER() OVER (
# MAGIC             PARTITION BY CustomerID
# MAGIC             ORDER BY
# MAGIC                 TO_DATE(VisitDate) DESC,
# MAGIC                 VisitID DESC
# MAGIC         ) AS rn
# MAGIC     FROM glow_beauty.bronze.customer_visits
# MAGIC )
# MAGIC SELECT
# MAGIC     c.CustomerID,
# MAGIC     l.LocationID,
# MAGIC     TRIM(c.CustomerName) AS CustomerName,
# MAGIC     c.PhoneNumber
# MAGIC FROM customer_latest c
# MAGIC LEFT JOIN glow_beauty.silver.location l
# MAGIC     ON TRIM(c.County) = l.County
# MAGIC     AND TRIM(c.Location) = l.Location
# MAGIC WHERE c.rn = 1;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.silver.fact_customer_visits AS
# MAGIC SELECT
# MAGIC     VisitID,
# MAGIC     CustomerID,
# MAGIC     EmployeeID,
# MAGIC     ServiceID,
# MAGIC     LocationID,
# MAGIC     DateID,
# MAGIC     ServiceAmount,
# MAGIC     Rating
# MAGIC FROM glow_beauty.silver.customer_visits;

# COMMAND ----------

# MAGIC %md
# MAGIC **PREVIEW SILVER TABLES**

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * 
# MAGIC FROM glow_beauty.silver.location 
# MAGIC LIMIT 5;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM glow_beauty.silver.services
# MAGIC LIMIT 5;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM glow_beauty.silver.employees
# MAGIC LIMIT 5;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM glow_beauty.silver.customer_visits
# MAGIC LIMIT 5;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM glow_beauty.silver.customers
# MAGIC LIMIT 5;

# COMMAND ----------

# MAGIC %md
# MAGIC **DATA VALIDATION**

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT 'customers' AS TableName, COUNT(*) AS TotalRows
# MAGIC FROM glow_beauty.silver.customers
# MAGIC UNION ALL
# MAGIC SELECT 'employees', COUNT(*)
# MAGIC FROM glow_beauty.silver.employees
# MAGIC UNION ALL
# MAGIC SELECT 'services', COUNT(*)
# MAGIC FROM glow_beauty.silver.services
# MAGIC UNION ALL
# MAGIC SELECT 'location', COUNT(*)
# MAGIC FROM glow_beauty.silver.location
# MAGIC UNION ALL
# MAGIC SELECT 'datedim', COUNT(*)
# MAGIC FROM glow_beauty.silver.datedim
# MAGIC UNION ALL
# MAGIC SELECT 'customer_visits', COUNT(*)
# MAGIC FROM glow_beauty.silver.customer_visits;

# COMMAND ----------

# MAGIC %md
# MAGIC **Validate relationships and data quality**

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC COUNT(*) AS TotalVisits,
# MAGIC SUM(CASE WHEN VisitID IS NULL THEN 1 ELSE 0 END) AS MissingVisitID,
# MAGIC SUM(CASE WHEN CustomerID IS NULL THEN 1 ELSE 0 END) AS MissingCustomerID,
# MAGIC SUM(CASE WHEN EmployeeID IS NULL THEN 1 ELSE 0 END) AS MissingEmployeeID,
# MAGIC SUM(CASE WHEN ServiceID IS NULL THEN 1 ELSE 0 END) AS MissingServiceID,
# MAGIC SUM(CASE WHEN LocationID IS NULL THEN 1 ELSE 0 END) AS MissingLocationID,
# MAGIC SUM(CASE WHEN DateID IS NULL THEN 1 ELSE 0 END) AS MissingDateID,
# MAGIC SUM(CASE WHEN ServiceAmount IS NULL THEN 1 ELSE 0 END) AS MissingServiceAmount,
# MAGIC SUM(CASE WHEN Rating IS NULL THEN 1 ELSE 0 END) AS MissingRating
# MAGIC FROM glow_beauty.silver.customer_visits;

# COMMAND ----------

# MAGIC %md
# MAGIC **Check referential integrity**

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC COUNT(*) AS TotalVisits,
# MAGIC SUM(CASE WHEN c.CustomerID IS NULL THEN 1 ELSE 0 END) AS InvalidCustomers,
# MAGIC SUM(CASE WHEN e.EmployeeID IS NULL THEN 1 ELSE 0 END) AS InvalidEmployees,
# MAGIC SUM(CASE WHEN s.ServiceID IS NULL THEN 1 ELSE 0 END) AS InvalidServices,
# MAGIC SUM(CASE WHEN l.LocationID IS NULL THEN 1 ELSE 0 END) AS InvalidLocations,
# MAGIC SUM(CASE WHEN d.DateID IS NULL THEN 1 ELSE 0 END) AS InvalidDates
# MAGIC FROM glow_beauty.silver.customer_visits v
# MAGIC LEFT JOIN glow_beauty.silver.customers c
# MAGIC     ON v.CustomerID = c.CustomerID
# MAGIC LEFT JOIN glow_beauty.silver.employees e
# MAGIC     ON v.EmployeeID = e.EmployeeID
# MAGIC LEFT JOIN glow_beauty.silver.services s
# MAGIC     ON v.ServiceID = s.ServiceID
# MAGIC LEFT JOIN glow_beauty.silver.location l
# MAGIC     ON v.LocationID = l.LocationID
# MAGIC LEFT JOIN glow_beauty.silver.datedim d
# MAGIC     ON v.DateID = d.DateID;

# COMMAND ----------

# MAGIC %md
# MAGIC **GOLD LAYER**

# COMMAND ----------

# MAGIC %md
# MAGIC 1. BUSINESS OVERVIEW

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.gold.business_kpis AS
# MAGIC SELECT
# MAGIC     ROUND(SUM(ServiceAmount), 2) AS TotalRevenue,
# MAGIC     COUNT(DISTINCT VisitID) AS TotalVisits,
# MAGIC     COUNT(DISTINCT CustomerID) AS UniqueCustomers,
# MAGIC     ROUND(AVG(Rating), 0) AS AverageCustomerRating
# MAGIC FROM glow_beauty.silver.customer_visits;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.gold.revenue_by_service AS
# MAGIC SELECT
# MAGIC s.ServiceName,
# MAGIC s.Category,
# MAGIC COUNT(v.VisitID) AS TotalVisits,
# MAGIC SUM(v.ServiceAmount) AS TotalRevenue,
# MAGIC ROUND(AVG(v.ServiceAmount), 2) AS AvgRevenue
# MAGIC FROM glow_beauty.silver.customer_visits v
# MAGIC LEFT JOIN glow_beauty.silver.services s
# MAGIC     ON v.ServiceID = s.ServiceID
# MAGIC GROUP BY s.ServiceName, s.Category
# MAGIC ORDER BY TotalRevenue DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.gold.monthly_revenue AS
# MAGIC SELECT
# MAGIC     d.Year,
# MAGIC     d.Month,
# MAGIC     DATE_FORMAT(d.VisitDate, 'yyyy-MM') AS YearMonth,
# MAGIC     COUNT(v.VisitID) AS TotalVisits,
# MAGIC     SUM(v.ServiceAmount) AS TotalRevenue
# MAGIC FROM glow_beauty.silver.customer_visits v
# MAGIC JOIN glow_beauty.silver.datedim d
# MAGIC     ON v.DateID = d.DateID
# MAGIC GROUP BY d.Year, d.Month, DATE_FORMAT(d.VisitDate, 'yyyy-MM')
# MAGIC ORDER BY d.Year, d.Month;

# COMMAND ----------

# MAGIC %md
# MAGIC 2. EMPLOYEE ANALYTICS

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.gold.employee_kpis AS
# MAGIC SELECT
# MAGIC     (SELECT COUNT(DISTINCT EmployeeID)
# MAGIC      FROM glow_beauty.silver.employees) AS TotalEmployees,
# MAGIC     (SELECT COUNT(DISTINCT VisitID)
# MAGIC      FROM glow_beauty.silver.customer_visits) AS TotalVisits,
# MAGIC     (SELECT ROUND(AVG(Rating), 2)
# MAGIC      FROM glow_beauty.silver.customer_visits) AS AvgRating,
# MAGIC     (SELECT ROUND(SUM(ServiceAmount), 2)
# MAGIC      FROM glow_beauty.silver.customer_visits) AS TotalRevenue;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC TotalEmployees,
# MAGIC TotalVisits,
# MAGIC AvgRating,
# MAGIC TotalRevenue
# MAGIC FROM glow_beauty.gold.employee_kpis;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.gold.employee_performance AS
# MAGIC SELECT
# MAGIC e.EmployeeName,
# MAGIC s.ServiceName,
# MAGIC COUNT(DISTINCT(v.VisitID)) AS TotalVisits,
# MAGIC ROUND(AVG(v.Rating), 2) AS AvgRating,
# MAGIC ROUND(SUM(v.ServiceAmount), 2) AS TotalRevenue
# MAGIC FROM glow_beauty.silver.employees e
# MAGIC LEFT JOIN glow_beauty.silver.services s
# MAGIC     ON e.ServiceID = s.ServiceID
# MAGIC LEFT JOIN glow_beauty.silver.customer_visits v
# MAGIC     ON e.EmployeeID = v.EmployeeID
# MAGIC     GROUP BY e.EmployeeID, e.EmployeeName, s.ServiceName
# MAGIC     ORDER BY TotalRevenue DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM glow_beauty.gold.employee_performance;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.gold.revenue_by_category AS
# MAGIC SELECT
# MAGIC s.Category,
# MAGIC COUNT(v.VisitID) AS TotalVisits,
# MAGIC ROUND(SUM(v.ServiceAmount), 2) AS TotalRevenue
# MAGIC FROM glow_beauty.silver.customer_visits v
# MAGIC JOIN glow_beauty.silver.services s
# MAGIC     ON v.ServiceID = s.ServiceID
# MAGIC     GROUP BY s.Category
# MAGIC     ORDER BY TotalRevenue DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.gold.employee_leave AS
# MAGIC SELECT
# MAGIC EmployeeName,
# MAGIC LeaveDaysTaken
# MAGIC FROM glow_beauty.silver.employees
# MAGIC ORDER BY LeaveDaysTaken DESC;

# COMMAND ----------

# MAGIC %md
# MAGIC 3. CUSTOMER ANALYTICS

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE glow_beauty.gold.customer_analysis AS
# MAGIC WITH customer_summary AS (
# MAGIC     SELECT
# MAGIC         v.CustomerID,
# MAGIC         c.CustomerName,
# MAGIC         COUNT(DISTINCT v.VisitID) AS TotalVisits,
# MAGIC         ROUND(SUM(v.ServiceAmount), 2) AS TotalRevenue,
# MAGIC         MIN(TO_DATE(d.VisitDate)) AS FirstVisitDate,
# MAGIC         MAX(TO_DATE(d.VisitDate)) AS LastVisitDate,
# MAGIC         DATEDIFF(
# MAGIC             TO_DATE('2026-12-13'),
# MAGIC             MAX(TO_DATE(d.VisitDate))
# MAGIC         ) AS NumDaysSinceLastVisit
# MAGIC     FROM glow_beauty.silver.customer_visits v
# MAGIC     JOIN glow_beauty.silver.customers c
# MAGIC         ON v.CustomerID = c.CustomerID
# MAGIC     JOIN glow_beauty.silver.datedim d
# MAGIC         ON v.DateID = d.DateID
# MAGIC     GROUP BY
# MAGIC         v.CustomerID,
# MAGIC         c.CustomerName
# MAGIC ),
# MAGIC
# MAGIC customer_frequency AS (
# MAGIC     SELECT
# MAGIC         *,
# MAGIC         ROUND(
# MAGIC             TotalVisits /
# MAGIC             GREATEST(
# MAGIC                 MONTHS_BETWEEN(LastVisitDate, FirstVisitDate) + 1,
# MAGIC                 1
# MAGIC             ),
# MAGIC             2
# MAGIC         ) AS VisitsPerMonth
# MAGIC     FROM customer_summary
# MAGIC )
# MAGIC
# MAGIC SELECT
# MAGIC     CustomerID,
# MAGIC     CustomerName,
# MAGIC     TotalRevenue,
# MAGIC     TotalVisits,
# MAGIC     FirstVisitDate,
# MAGIC     LastVisitDate,
# MAGIC     NumDaysSinceLastVisit,
# MAGIC     VisitsPerMonth,
# MAGIC
# MAGIC     CASE
# MAGIC         WHEN VisitsPerMonth < 0.5 THEN 'Less than once a month'
# MAGIC         WHEN VisitsPerMonth < 1.0 THEN 'Approximately once a month'
# MAGIC         WHEN VisitsPerMonth < 2.0 THEN '1–2 times a month'
# MAGIC         WHEN VisitsPerMonth < 3.0 THEN '2–3 times a month'
# MAGIC         WHEN VisitsPerMonth < 4.0 THEN '3–4 times a month'
# MAGIC         WHEN VisitsPerMonth < 5.0 THEN '4–5 times a month'
# MAGIC         ELSE '5+ times a month'
# MAGIC     END AS VisitFrequency,
# MAGIC
# MAGIC     CASE
# MAGIC         WHEN NumDaysSinceLastVisit > 60 THEN 'Inactive'
# MAGIC         WHEN NumDaysSinceLastVisit BETWEEN 31 AND 60 THEN 'At Risk'
# MAGIC         WHEN TotalVisits = 1 THEN 'New'
# MAGIC         ELSE 'Active'
# MAGIC     END AS CustomerStatus
# MAGIC
# MAGIC FROM customer_frequency
# MAGIC ORDER BY TotalRevenue DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC COUNT(*) AS Ttl
# MAGIC FROM glow_beauty.gold.customer_analysis;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM glow_beauty.gold.customer_analysis;