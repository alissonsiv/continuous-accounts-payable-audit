# Databricks notebook source
# MAGIC %md
# MAGIC ### Configurações e função de gravação

# COMMAND ----------

from pyspark.sql import functions as F

SOURCE = "workspace.ap_source"

spark.conf.set("spark.sql.session.timeZone", "America/Sao_Paulo")

def save(df, name):
    df.write.format("delta").mode("overwrite").saveAsTable(
        f"{SOURCE}.{name}"
    )
    print(f"{name}: {spark.table(f'{SOURCE}.{name}').count():,} registros")

def load(name):
    return spark.table(f"{SOURCE}.{name}")

def identifier(prefix, number):
    return F.format_string(f"{prefix}-%07d", number.cast("long"))

def date_offset(column, days):
    return F.date_add(column, days)

print("Data generator initialized.")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gerar dados cadastrais

# COMMAND ----------

# 01. COMPANIES

companies = spark.createDataFrame(
    [
        ("COMP-0000001", "Atlas Industrial SP", "SP"),
        ("COMP-0000002", "Atlas Industrial MG", "MG"),
        ("COMP-0000003", "Atlas Industrial PR", "PR"),
        ("COMP-0000004", "Atlas Industrial RJ", "RJ"),
        ("COMP-0000005", "Atlas Industrial SC", "SC")
    ],
    ["company_id", "company_name", "state"]
).withColumn("currency", F.lit("BRL"))

save(companies, "companies")


# 02. SUPPLIERS

suppliers = spark.range(1, 2001).select(
    identifier("SUP", F.col("id")).alias("supplier_id"),
    identifier("COMP", (F.col("id") - 1) % 5 + 1).alias("company_id"),
    F.concat(F.lit("Synthetic Supplier "), F.col("id")).alias("supplier_name"),
    F.format_string("TEST-%014d", F.col("id")).alias("tax_id"),
    F.when(F.col("id") > 1900, "INACTIVE")
     .otherwise("ACTIVE").alias("supplier_status"),
    F.lit("2024-01-01").cast("date").alias("registration_date"),
    F.when(F.col("id") > 1900, F.lit("2026-01-01"))
     .otherwise(F.lit("2024-01-01"))
     .cast("date").alias("status_effective_date")
)

save(suppliers, "suppliers")


# 03. EMPLOYEES

roles = F.array(*[F.lit(x) for x in [
    "ANALYST", "BUYER", "RECEIVER", "TREASURY",
    "SUPERVISOR", "COORDINATOR", "MANAGER",
    "DIRECTOR", "CFO", "MASTER_DATA"
]])

employees = (
    spark.range(1, 501)
    .withColumn("role_index", (F.floor((F.col("id") - 1) / 5) % 10).cast("int"))
    .select(
        identifier("EMP", F.col("id")).alias("employee_id"),
        identifier("COMP", (F.col("id") - 1) % 5 + 1).alias("company_id"),
        F.concat(F.lit("Synthetic Employee "), F.col("id")).alias("employee_name"),
        F.element_at(roles, F.col("role_index") + 1).alias("job_position"),
        F.lit("ACTIVE").alias("employee_status")
    )
)

save(employees, "employees")


# 04. SUPPLIER BANK ACCOUNTS

bank_accounts = spark.range(1, 3001).select(
    identifier("BANK", F.col("id")).alias("bank_account_id"),
    identifier("SUP", (F.col("id") - 1) % 2000 + 1).alias("supplier_id"),
    F.lit("001").alias("bank_code"),
    F.format_string("%04d", F.col("id") % 500 + 1).alias("branch_number"),
    F.format_string("TEST-%010d", F.col("id")).alias("account_number"),
    (F.col("id") <= 2000).alias("is_primary"),
    F.lit("ACTIVE").alias("account_status"),
    F.lit("2025-01-01").cast("date").alias("valid_from"),
    F.lit(None).cast("date").alias("valid_to")
)

save(bank_accounts, "supplier_bank_accounts")


# 05. SUPPLIER CHANGE LOG

supplier_changes = (
    spark.range(1, 10001)
    .withColumn("supplier_seq", (F.col("id") - 1) % 2000 + 1)
    .withColumn("company_seq", (F.col("supplier_seq") - 1) % 5 + 1)
    .select(
        identifier("CHG", F.col("id")).alias("change_id"),
        identifier("SUP", F.col("supplier_seq")).alias("supplier_id"),
        F.lit("ADDRESS").alias("changed_field"),
        F.concat(F.lit("OLD-"), F.col("id")).alias("old_value"),
        F.concat(F.lit("NEW-"), F.col("id")).alias("new_value"),
        date_offset(
            F.lit("2026-01-01").cast("date"),
            (F.col("id") % 365).cast("int")
        ).alias("change_date"),
        identifier("EMP", F.col("company_seq") + 45).alias("changed_by"),
        identifier("EMP", F.col("company_seq") + 20).alias("approved_by"),
        F.lit("APPROVED").alias("approval_status")
    )
)

save(supplier_changes, "supplier_change_log")


# 06. APPROVAL LIMITS

positions = [
    ("SUPERVISOR", 10000),
    ("COORDINATOR", 50000),
    ("MANAGER", 150000),
    ("DIRECTOR", 500000),
    ("CFO", 2000000)
]

categories = [
    "MATERIALS", "SERVICES", "OPERATING_EXPENSES", "CAPEX"
]

limits = spark.createDataFrame(
    [
        (f"COMP-{c:07d}", role, category, limit)
        for c in range(1, 6)
        for role, limit in positions
        for category in categories
    ],
    ["company_id", "job_position", "expense_category", "approval_limit"]
).withColumn(
    "approval_limit", F.col("approval_limit").cast("decimal(18,2)")
).withColumn(
    "currency", F.lit("BRL")
).withColumn(
    "valid_from", F.lit("2026-01-01").cast("date")
).withColumn(
    "valid_to", F.lit("2026-12-31").cast("date")
)

save(limits, "approval_limits")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gerar compras, recebimentos e notas fiscais

# COMMAND ----------

# 07. PURCHASE ORDERS

expense_categories = F.array(*[F.lit(x) for x in categories])

orders = (
    spark.range(1, 30001)
    .withColumn("supplier_seq", (F.col("id") - 1) % 1900 + 1)
    .withColumn("company_seq", (F.col("supplier_seq") - 1) % 5 + 1)
    .select(
        identifier("PO", F.col("id")).alias("po_id"),
        identifier("SUP", F.col("supplier_seq")).alias("supplier_id"),
        identifier("COMP", F.col("company_seq")).alias("company_id"),
        date_offset(
            F.lit("2026-01-01").cast("date"),
            (F.col("id") % 280).cast("int")
        ).alias("po_date"),
        F.element_at(
            expense_categories,
            (F.col("id") % 4 + 1).cast("int")
        ).alias("expense_category"),
        (500 + F.col("id") * 137 % 49500)
        .cast("decimal(18,2)").alias("po_amount"),
        identifier("EMP", F.col("company_seq") + 5).alias("requested_by"),
        F.lit("BRL").alias("currency"),
        F.lit("APPROVED").alias("po_status"),
        F.lit(True).alias("requires_receipt")
    )
)

save(orders, "purchase_orders")

po = load("purchase_orders").withColumn(
    "seq", F.regexp_extract("po_id", r"(\d+)$", 1).cast("long")
)


# 08. GOODS RECEIPTS

receipt_base = po.withColumn(
    "parts",
    F.when(F.col("seq") <= 5000, F.array(F.lit(1), F.lit(2)))
     .otherwise(F.array(F.lit(1)))
).withColumn(
    "part", F.explode("parts")
)

receipts = receipt_base.select(
    identifier(
        "GR", F.col("seq") + (F.col("part") - 1) * 30000
    ).alias("receipt_id"),
    "po_id",
    "company_id",
    "supplier_id",
    date_offset("po_date", F.col("part") * 5).alias("receipt_date"),
    F.when(F.col("seq") > 5000, F.col("po_amount"))
     .when(F.col("part") == 1, F.round(F.col("po_amount") * 0.6, 2))
     .otherwise(F.col("po_amount") - F.round(F.col("po_amount") * 0.6, 2))
     .cast("decimal(18,2)").alias("received_amount"),
    identifier(
        "EMP",
        F.regexp_extract("company_id", r"(\d+)$", 1).cast("long") + 10
    ).alias("received_by"),
    "currency",
    F.lit("ACCEPTED").alias("receipt_status")
)

save(receipts, "goods_receipts")


# 09. INVOICES

invoice_base = (
    po.withColumn(
        "parts",
        F.when(F.col("seq") <= 20000, F.array(F.lit(1), F.lit(2)))
         .otherwise(F.array(F.lit(1)))
    )
    .withColumn("part", F.explode("parts"))
    .withColumn("invoice_seq", F.col("seq") + (F.col("part") - 1) * 30000)
    .withColumn("invoice_date", date_offset("po_date", F.col("part") * 3 + 10))
)

invoices = invoice_base.select(
    identifier("INV", F.col("invoice_seq")).alias("invoice_id"),
    identifier("NF", F.col("invoice_seq")).alias("invoice_number"),
    F.lit("1").alias("invoice_series"),
    "po_id",
    "company_id",
    "supplier_id",
    "expense_category",
    "invoice_date",
    date_offset("invoice_date", 30).alias("due_date"),
    F.when(F.col("seq") > 20000, F.col("po_amount"))
     .when(F.col("part") == 1, F.round(F.col("po_amount") * 0.6, 2))
     .otherwise(F.col("po_amount") - F.round(F.col("po_amount") * 0.6, 2))
     .cast("decimal(18,2)").alias("invoice_amount"),
    identifier(
        "EMP",
        F.regexp_extract("company_id", r"(\d+)$", 1).cast("long")
    ).alias("created_by"),
    F.lit(True).alias("requires_po"),
    F.lit(True).alias("requires_receipt"),
    (F.col("invoice_seq") <= 30000).alias("requires_preliminary_approval"),
    F.lit("POSTED").alias("invoice_status"),
    "currency"
)

save(invoices, "invoices")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Gerar aprovações, pagamentos e logs

# COMMAND ----------

inv = (
    load("invoices")
    .withColumn("seq", F.regexp_extract("invoice_id", r"(\d+)$", 1).cast("long"))
    .withColumn("company_seq", F.regexp_extract("company_id", r"(\d+)$", 1).cast("long"))
)


# 10. APPROVALS

final_approvals = inv.select(
    identifier("APR", F.col("seq")).alias("approval_id"),
    "invoice_id",
    "company_id",
    identifier(
        "EMP",
        F.col("company_seq") +
        F.when(F.col("invoice_amount") <= 10000, 20).otherwise(25)
    ).alias("approver_id"),
    F.when(F.col("invoice_amount") <= 10000, "SUPERVISOR")
     .otherwise("COORDINATOR").alias("approver_position"),
    date_offset("invoice_date", 2).alias("approval_date"),
    F.lit("FINANCIAL").alias("approval_type"),
    F.lit("APPROVED").alias("approval_status"),
    F.col("invoice_amount").alias("approved_amount"),
    "currency"
)

preliminary = inv.filter(
    F.col("requires_preliminary_approval")
).select(
    identifier("APR", F.col("seq") + 50000).alias("approval_id"),
    "invoice_id",
    "company_id",
    identifier("EMP", F.col("company_seq") + 50).alias("approver_id"),
    F.lit("ANALYST").alias("approver_position"),
    date_offset("invoice_date", 1).alias("approval_date"),
    F.lit("DOCUMENT_VALIDATION").alias("approval_type"),
    F.lit("APPROVED").alias("approval_status"),
    F.lit(None).cast("decimal(18,2)").alias("approved_amount"),
    "currency"
)

save(final_approvals.unionByName(preliminary), "approvals")


# 11. PAYMENTS

primary_accounts = load("supplier_bank_accounts").filter(
    F.col("is_primary")
).select(
    "supplier_id",
    "bank_account_id",
    "bank_code",
    "branch_number",
    "account_number"
)

payment_base = (
    inv.join(primary_accounts, "supplier_id")
    .withColumn("installment_number", F.explode(F.array(F.lit(1), F.lit(2))))
    .withColumn("payment_seq", F.col("seq") + (F.col("installment_number") - 1) * 50000)
    .withColumn("payment_date", date_offset("invoice_date", F.col("installment_number") * 15))
    .withColumn("first_amount", F.round(F.col("invoice_amount") * 0.6, 2))
)

payments = payment_base.select(
    identifier("PAY", F.col("payment_seq")).alias("payment_id"),
    "invoice_id",
    "invoice_number",
    "po_id",
    "company_id",
    "supplier_id",
    "bank_account_id",
    "bank_code",
    "branch_number",
    "account_number",
    "installment_number",
    "payment_date",
    F.when(F.col("installment_number") == 1, F.col("first_amount"))
     .otherwise(F.col("invoice_amount") - F.col("first_amount"))
     .cast("decimal(18,2)").alias("payment_amount"),
    F.lit("PAID").alias("payment_status"),
    F.lit("BANK_TRANSFER").alias("payment_method"),
    identifier("EMP", F.col("company_seq") + 15).alias("released_by"),
    F.to_timestamp(
        F.concat(
            F.col("payment_date").cast("string"),
            F.lit(" 10:00:00")
        )
    ).alias("release_timestamp"),
    identifier("TXN", F.col("payment_seq")).alias("bank_transaction_id"),
    "currency"
)

save(payments, "payments")


# 12. ACTIVITY LOGS

invoice_logs = inv.select(
    identifier("LOG", F.col("seq")).alias("event_id"),
    "company_id",
    F.col("created_by").alias("user_id"),
    F.lit("INVOICE_CREATED").alias("event_type"),
    F.to_timestamp(
        F.concat(F.col("invoice_date").cast("string"), F.lit(" 09:00:00"))
    ).alias("event_timestamp"),
    "invoice_id",
    F.col("invoice_id").alias("object_id"),
    F.lit("INVOICE").alias("object_type"),
    F.lit("SUCCESS").alias("event_status")
)

payment_logs = load("payments").select(
    identifier(
        "LOG",
        F.regexp_extract("payment_id", r"(\d+)$", 1).cast("long") + 50000
    ).alias("event_id"),
    "company_id",
    F.col("released_by").alias("user_id"),
    F.lit("PAYMENT_RELEASED").alias("event_type"),
    F.col("release_timestamp").alias("event_timestamp"),
    "invoice_id",
    F.col("payment_id").alias("object_id"),
    F.lit("PAYMENT").alias("object_type"),
    F.lit("SUCCESS").alias("event_status")
)

save(invoice_logs.unionByName(payment_logs), "activity_logs")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Validação final

# COMMAND ----------

expected = {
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

results = []

for table, volume in expected.items():
    actual = load(table).count()
    results.append(
        (table, volume, actual, "PASS" if actual == volume else "FAIL")
    )

display(spark.createDataFrame(
    results,
    ["table_name", "expected", "actual", "status"]
))

assert all(r[3] == "PASS" for r in results)

print("Total tables:", len(results))
print("Total records:", sum(r[2] for r in results))
print("DATA GENERATION COMPLETED")