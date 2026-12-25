# Glow Beauty Salon – Data Analytics Project

## Project Overview

This project focuses on transforming Glow Beauty Salon's raw business data into meaningful insights that support better business decision-making.

The objective was to build an end-to-end data analytics solution using Python, Databricks, and Power BI, allowing the business to understand its revenue performance, customer behaviour, employee performance, and service demand.

## Problem Statement

The client was experiencing difficulties analysing her salon's business data. Cleaning and preparing the data for analysis was becoming increasingly time-consuming and required a lot of manual effort.

This made it challenging to consistently obtain accurate insights into business performance, including revenue trends, customer visits, employee performance, and popular services.

The client needed a more structured and efficient solution to clean, organise, store, and analyse the data.

## Solution

I developed an end-to-end data analytics pipeline using Python, Databricks, and Power BI.

The solution involved:

1. **Data Exploration using Google Colab:** Initially explored the raw dataset using Python to understand its structure, identify data quality issues, and assess the information available for analysis.
2. **Data Transformation using Databricks:** Implemented the Medallion Architecture (Bronze, Silver, and Gold layers) to organise and process the data.
   - **Bronze:** Stored the raw source data.
   - **Silver:** Cleaned, transformed, and structured the data into relevant tables.
   - **Gold:** Created a consolidated reporting table containing the data required for business analysis.
3. **Data Visualisation using Power BI:** Connected Power BI to the Gold layer and developed an interactive dashboard to monitor key business performance indicators.

## Project Architecture

**Data Exploration → Databricks Medallion Architecture → Power BI Dashboard**

- Google Colab – Initial data exploration.
- Databricks Bronze – Raw data storage.
- Databricks Silver – Data cleaning and transformation.
- Databricks Gold – Analytics-ready reporting data.
- Power BI – Interactive dashboard and KPI reporting.

## Key Performance Indicators (KPIs)

The Power BI dashboard provides insights into:

- Total Revenue
- Total Visits
- Number of Customers
- Number of Employees
- Revenue by Service Category
- Monthly Revenue Trends
- Top Revenue-Generating Category
- Most Popular Service Category
- Best and Lowest Performing Months

## Dashboard Preview

The Power BI dashboard consists of three pages:

### 1. Business Overview

Provides a high-level overview of salon performance, including revenue, visits, customers, employees, revenue by category, and monthly revenue trends.

[View Business Overview Dashboard](https://github.com/IamGeorge254/Glow_beauty_shop/blob/main/Salon%20Dashboard/Screenshot%202026-12-25%20195444.png)

### 2. Employee Analytics

Provides insights into employee performance, revenue contribution, customer visits, ratings, and service category performance.

[View Employee Analytics Dashboard](https://github.com/IamGeorge254/Glow_beauty_shop/blob/main/Salon%20Dashboard/Screenshot%202026-12-25%20195451.png)

### 3. Customer Analytics

Provides insights into customer activity, visit frequency, spending behaviour, and customer retention patterns.

[View Customer Analytics Dashboard](https://github.com/IamGeorge254/Glow_beauty_shop/blob/main/Salon%20Dashboard/Screenshot%202026-12-25%20195458.png)

## Tools and Technologies

- Python
- Google Colab
- Databricks
- SQL
- Medallion Architecture
- Power BI
- DAX

## Project Notebooks

**1. Initial Data Exploration – Google Colab**

[View Data Exploration Notebook](https://github.com/IamGeorge254/Glow_beauty_shop/blob/main/glow_beauty_salon.ipynb)

**2. Databricks – Medallion Architecture and Data Transformation**

[View Databricks Notebook](https://github.com/IamGeorge254/Glow_beauty_shop/blob/main/glow_beauty_workspace.ipynb)

## Outcome

The project replaced a largely manual data preparation process with a structured analytics workflow. By implementing the Medallion Architecture in Databricks and developing an interactive Power BI dashboard, the client can now access organised business data and monitor important performance indicators more efficiently.

The solution provides a foundation for data-driven decisions around revenue, customer activity, services, and employee performance.

---

**Developed by:** George Kinuthia Mwaura
