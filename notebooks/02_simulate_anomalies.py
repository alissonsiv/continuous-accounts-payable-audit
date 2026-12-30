# Databricks notebook source
# MAGIC %md
# MAGIC ### Configuração

# COMMAND ----------

from pyspark.sql import functions as F

SOURCE = "workspace.ap_source"

def execute(query):
    spark.sql(query)
    print("Operation completed.")

print("Anomaly simulation initialized.")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Grupo 01: Cadastro de fornecedores

# COMMAND ----------

# AP-001 — Duplicate Supplier Tax IDs

execute(f"""
UPDATE {SOURCE}.suppliers
SET tax_id = 'TEST-00000000000001'
WHERE supplier_id = 'SUP-0000002'
""")

# AP-002 — Shared Bank Accounts

execute(f"""
UPDATE {SOURCE}.supplier_bank_accounts
SET bank_code = '001',
    branch_number = '0004',
    account_number = 'TEST-0000000003'
WHERE bank_account_id = 'BANK-0000004'
""")

# AP-003 — Inactive Supplier Payments

execute(f"""
UPDATE {SOURCE}.suppliers
SET supplier_status = 'INACTIVE',
    status_effective_date = DATE '2026-01-01'
WHERE supplier_id = 'SUP-0000005'
""")

# AP-004 — Recent Bank Account Changes

execute(f"""
MERGE INTO {SOURCE}.supplier_change_log c
USING (
    SELECT supplier_id,
           bank_account_id,
           date_sub(payment_date, 2) AS change_date
    FROM {SOURCE}.payments
    WHERE payment_id = 'PAY-0000006'
) p
ON c.change_id = 'CHG-0000001'
WHEN MATCHED THEN UPDATE SET
    c.supplier_id = p.supplier_id,
    c.changed_field = 'BANK_ACCOUNT',
    c.old_value = 'PREVIOUS_ACCOUNT',
    c.new_value = p.bank_account_id,
    c.change_date = p.change_date
""")

print("GROUP 01 COMPLETED")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Grupo 02: Compras e documentos fiscais

# COMMAND ----------

# AP-005 — Missing Purchase Orders

execute(f"""
UPDATE {SOURCE}.invoices
SET po_id = NULL
WHERE invoice_id = 'INV-0000007'
""")

# AP-006 — Missing Goods Receipts

execute(f"""
UPDATE {SOURCE}.goods_receipts
SET receipt_status = 'CANCELLED'
WHERE po_id = 'PO-0000008'
""")

# AP-007 — Three-Way Match Exceptions

execute(f"""
UPDATE {SOURCE}.invoices
SET invoice_amount = 99999.00
WHERE invoice_id = 'INV-0000009'
""")

# AP-008 — Duplicate Invoices

execute(f"""
UPDATE {SOURCE}.invoices
SET invoice_number = 'NF-0000010'
WHERE invoice_id = 'INV-0030010'
""")

print("GROUP 02 COMPLETED")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Grupo 03: Aprovações e controles internos

# COMMAND ----------

# AP-009 — Missing Approvals

execute(f"""
UPDATE {SOURCE}.approvals
SET approval_status = 'PENDING'
WHERE invoice_id = 'INV-0000011'
AND approval_type = 'FINANCIAL'
""")

# AP-010 — Approval Limit Violations

execute(f"""
UPDATE {SOURCE}.approvals
SET approver_id = 'EMP-0000022',
    approver_position = 'SUPERVISOR',
    approved_amount = 75000.00
WHERE invoice_id = 'INV-0000012'
AND approval_type = 'FINANCIAL'
""")

# AP-011 — Segregation of Duties Conflicts

execute(f"""
MERGE INTO {SOURCE}.payments p
USING {SOURCE}.invoices i
ON p.invoice_id = i.invoice_id
AND p.payment_id = 'PAY-0000013'
WHEN MATCHED THEN UPDATE SET
    p.released_by = i.created_by
""")

execute(f"""
MERGE INTO {SOURCE}.activity_logs l
USING {SOURCE}.payments p
ON l.object_id = p.payment_id
AND l.object_type = 'PAYMENT'
AND p.payment_id = 'PAY-0000013'
WHEN MATCHED THEN UPDATE SET
    l.user_id = p.released_by
""")

# AP-012 — Potential Expense Splitting

execute(f"""
UPDATE {SOURCE}.purchase_orders
SET supplier_id = 'SUP-0000014',
    company_id = 'COMP-0000004',
    requested_by = 'EMP-0000009',
    expense_category = 'SERVICES',
    po_date = DATE '2026-01-10',
    po_amount = 9000.00
WHERE po_id IN (
    'PO-0000014',
    'PO-0001914',
    'PO-0003814'
)
""")

print("GROUP 03 COMPLETED")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Grupo 04: Pagamentos

# COMMAND ----------

# AP-013 — Exact Duplicate Payments

execute(f"""
MERGE INTO {SOURCE}.payments p
USING (
    SELECT *
    FROM {SOURCE}.payments
    WHERE payment_id = 'PAY-0000015'
) s
ON p.payment_id = 'PAY-0100001'
WHEN NOT MATCHED THEN INSERT (
    payment_id, invoice_id, invoice_number,
    po_id, company_id, supplier_id,
    bank_account_id, bank_code, branch_number,
    account_number, installment_number,
    payment_date, payment_amount,
    payment_status, payment_method,
    released_by, release_timestamp,
    bank_transaction_id, currency
)
VALUES (
    'PAY-0100001', s.invoice_id, s.invoice_number,
    s.po_id, s.company_id, s.supplier_id,
    s.bank_account_id, s.bank_code, s.branch_number,
    s.account_number, s.installment_number,
    s.payment_date, s.payment_amount,
    s.payment_status, s.payment_method,
    s.released_by, s.release_timestamp,
    'TXN-0100001', s.currency
)
""")

# AP-014 — Fuzzy Duplicate Payments

execute(f"""
MERGE INTO {SOURCE}.payments p
USING (
    SELECT *
    FROM {SOURCE}.payments
    WHERE payment_id = 'PAY-0000016'
) s
ON p.payment_id = 'PAY-0100002'
WHEN NOT MATCHED THEN INSERT (
    payment_id, invoice_id, invoice_number,
    po_id, company_id, supplier_id,
    bank_account_id, bank_code, branch_number,
    account_number, installment_number,
    payment_date, payment_amount,
    payment_status, payment_method,
    released_by, release_timestamp,
    bank_transaction_id, currency
)
VALUES (
    'PAY-0100002', s.invoice_id,
    CONCAT(s.invoice_number, 'A'),
    s.po_id, s.company_id, s.supplier_id,
    s.bank_account_id, s.bank_code, s.branch_number,
    s.account_number, s.installment_number,
    DATE_ADD(s.payment_date, 1),
    s.payment_amount + 0.03,
    s.payment_status, s.payment_method,
    s.released_by,
    s.release_timestamp + INTERVAL 1 DAY,
    'TXN-0100002', s.currency
)
""")

# AP-015 — Overpayments

execute(f"""
UPDATE {SOURCE}.payments
SET payment_amount = 99999.00
WHERE payment_id = 'PAY-0000017'
""")

# AP-016 — Unauthorized Payment Hours

execute(f"""
UPDATE {SOURCE}.payments
SET release_timestamp = CAST(
    CONCAT(CAST(payment_date AS STRING), ' 23:30:00')
    AS TIMESTAMP
)
WHERE payment_id = 'PAY-0000018'
""")

print("GROUP 04 COMPLETED")

# COMMAND ----------

# MAGIC %md
# MAGIC ### Ground Truth

# COMMAND ----------

scenarios = [
    ("AP-001", "Duplicate Supplier Tax IDs", "SUP-0000002", "HIGH"),
    ("AP-002", "Shared Bank Accounts", "BANK-0000004", "CRITICAL"),
    ("AP-003", "Inactive Supplier Payments", "SUP-0000005", "HIGH"),
    ("AP-004", "Recent Bank Account Changes", "PAY-0000006", "CRITICAL"),
    ("AP-005", "Missing Purchase Orders", "INV-0000007", "HIGH"),
    ("AP-006", "Missing Goods Receipts", "PO-0000008", "HIGH"),
    ("AP-007", "Three-Way Match Exceptions", "INV-0000009", "HIGH"),
    ("AP-008", "Duplicate Invoices", "INV-0030010", "HIGH"),
    ("AP-009", "Missing Approvals", "INV-0000011", "CRITICAL"),
    ("AP-010", "Approval Limit Violations", "INV-0000012", "HIGH"),
    ("AP-011", "Segregation of Duties Conflicts", "PAY-0000013", "CRITICAL"),
    ("AP-012", "Potential Expense Splitting", "PO-0000014", "HIGH"),
    ("AP-013", "Exact Duplicate Payments", "PAY-0100001", "CRITICAL"),
    ("AP-014", "Fuzzy Duplicate Payments", "PAY-0100002", "HIGH"),
    ("AP-015", "Overpayments", "PAY-0000017", "HIGH"),
    ("AP-016", "Unauthorized Payment Hours", "PAY-0000018", "MEDIUM")
]

ground_truth = spark.createDataFrame(
    scenarios,
    ["test_id", "test_name", "reference_id", "severity"]
)

ground_truth.write.format("delta").mode("overwrite").saveAsTable(
    f"{SOURCE}.ground_truth"
)

display(ground_truth)

print("Simulated scenarios:", ground_truth.count())
print("ANOMALY SIMULATION COMPLETED")