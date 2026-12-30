# Dicionário de dados

## Origem — workspace.ap_source

| Tabela | Granularidade / chave | Campos relevantes | Linhas iniciais |
|---|---|---|---:|
| companies | Empresa / company_id | company_name, state, currency | 5 |
| suppliers | Fornecedor / supplier_id | company_id, tax_id, supplier_status, status_effective_date | 2000 |
| employees | Colaborador / employee_id | company_id, job_position, employee_status | 500 |
| supplier_bank_accounts | Conta / bank_account_id | supplier_id, bank_code, branch_number, account_number, valid_from, valid_to | 3000 |
| supplier_change_log | Alteração / change_id | supplier_id, changed_field, old_value, new_value, change_date | 10000 |
| approval_limits | Empresa, cargo, categoria, moeda e vigência | approval_limit, valid_from, valid_to | 100 |
| purchase_orders | Pedido / po_id | supplier_id, company_id, po_amount, po_date, requested_by | 30000 |
| goods_receipts | Recebimento / receipt_id | po_id, received_amount, receipt_date, receipt_status | 35000 |
| invoices | Nota / invoice_id | invoice_number, invoice_series, po_id, invoice_amount, invoice_date | 50000 |
| approvals | Aprovação / approval_id | invoice_id, approver_id, approved_amount, approval_type, approval_status | 80000 |
| payments | Pagamento / payment_id | invoice_id, supplier_id, installment_number, payment_amount, payment_date, release_timestamp | 100000 |
| activity_logs | Evento / event_id | user_id, event_type, event_timestamp, invoice_id, object_id | 150000 |
| ground_truth | Cenário simulado | test_id, test_name, reference_id, severity | 16 após simulação |

As quantidades são as previstas pelo gerador; a simulação adiciona dois pagamentos. Valores monetários em BRL; identificadores fiscais e bancários fictícios.

## Saída — audit_exceptions e audit_history

| Campo | Significado |
|---|---|
| exception_id | SHA-256 de test_id e reference_id |
| test_id, test_name, audit_group | Identificação da regra |
| severity | Criticidade inerente da regra |
| reference_id | Objeto sinalizado (pagamento, nota, pedido, aprovação, fornecedor ou conta) |
| company_id, supplier_id | Entidades associadas |
| amount, currency | Valor sinalizado quando aplicável; não necessariamente perda |
| evidence | Evidência textual consolidada |
| run_id, detected_at, rule_version | Rastreabilidade da execução |
| base_score, financial_score, risk_score | Componentes da pontuação |
| risk_level | Classificação final |
| investigation_status | Estado inicial OPEN |

`audit_summary` contém contagens, fornecedores e empresas distintos, média e máximo de pontuação por teste e execução.
