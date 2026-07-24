# property-valuation-pipeline
"Full-stack property valuation system built with FastAPI, PostgreSQL, SQLAlchemy, Streamlit dashboard, and Power BI."

# 🏠 Real Estate Property Valuation System

An end-to-end property valuation and analytics pipeline featuring a FastAPI backend, PostgreSQL relational database via SQLAlchemy, a Streamlit interactive web application, and a Power BI analytics dashboard.

---

## 🏗️ Architecture & Features

* **⚡ FastAPI Backend:** Exposes RESTful API endpoints for CRUD operations on property listings, automated batch CSV ingestion, machine learning valuation calculations, and system calculation audit logs.
* **🗄️ PostgreSQL Database:** Designed with SQLAlchemy ORM using relational mapping and cascading operations across three tables (`Property` ➔ `Prediction` ➔ `PredictionHistory`).
* **💻 Streamlit Web Dashboard:** Interactive user interface for managing property inventories, executing real-time ML valuations, searching records, and exporting system calculation reports.
* **📊 Power BI Visualizations:** Interactive business intelligence reporting for spatial density analysis and valuation market spreads (`Dashboard_property_valuation.pbix`).

---

## 🛠️ Project File Structure

```text
├── app.py                             # Streamlit Frontend Web Application
├── main.py                            # FastAPI Backend Application & Routes
├── database.py                        # Database Connection & Engine Setup
├── models.py                          # SQLAlchemy Relational Database Models
├── schemas.py                         # Pydantic Schemas for Request/Response Validation
├── Property_Valuation.ipynb          # Jupyter Notebook for EDA & Model Testing
├── house_price_prediction_results.csv # Sample Processed Data Output
├── Dashboard_property_valuation.pbix  # Power BI Interactive Dashboard
├── requirements.txt                   # Python Dependencies
└── README.md                          # Project Documentation

🧰 Tech Stack
Language: Python, SQL

Backend Framework: FastAPI, Uvicorn

Database & ORM: PostgreSQL, SQLAlchemy

Data Processing: Pandas, NumPy

Frontend UI: Streamlit

Business Intelligence: Power BI
