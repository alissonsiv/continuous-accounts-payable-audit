# Databricks notebook source
# MAGIC %md
# MAGIC ### Importações e parâmetros

# COMMAND ----------

import json
import uuid

from datetime import datetime
from zoneinfo import ZoneInfo
from pyspark.sql import functions as F
from pyspark.sql.window import Window

CONFIG = {
    "project": "Continuous Accounts Payable Audit",
    "environment": "DEVELOPMENT",
    "catalog": "workspace",
    "source_schema": "ap_source",
    "audit_mode": "READ_ONLY",
    "currency": "BRL",
    "timezone": "America/Sao_Paulo",
    "start_date": "2026-01-01",
    "end_date": "2026-12-31",
    "seed": 42,
    "bank_change_days": 7,
    "expense_splitting_days": 7,
    "duplicate_tolerance_days": 3,
    "duplicate_tolerance_amount": 0.05,
    "invoice_similarity": 0.90,
    "three_way_match_tolerance": 0.01,
    "authorized_start": "08:00",
    "authorized_end": "18:00"
}

print(json.dumps(CONFIG, indent=4))

# COMMAND ----------

# MAGIC %md
# MAGIC ### Criar o schema de origem

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC CREATE SCHEMA IF NOT EXISTS workspace.ap_source
# MAGIC COMMENT 'Synthetic ERP data for continuous auditing';
# MAGIC
# MAGIC SHOW SCHEMAS IN workspace;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Configurar os volumes de dados

# COMMAND ----------

DATA_CONFIG = {
    "companies": 5,
    "suppliers": 2000,
    "supplier_bank_accounts": 3000,
    "supplier_change_log": 10000,
    "employees": 500,
    "approval_limits": 100,
    "purchase_orders": 30000,
    "goods_receipts": 35000,
    "invoices": 50000,
    "approvals": 80000,
    "payments": 100000,
    "activity_logs": 150000
}

assert len(DATA_CONFIG) == 12
assert sum(DATA_CONFIG.values()) == 460605

print("Project:", CONFIG["project"])
print("Spark Version:", spark.version)
print("Datasets:", len(DATA_CONFIG))
print("Planned records:", sum(DATA_CONFIG.values()))
print("Audit Mode:", CONFIG["audit_mode"])
print("ENVIRONMENT SETUP COMPLETED")