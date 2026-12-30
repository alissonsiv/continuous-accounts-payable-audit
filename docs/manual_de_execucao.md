# Manual de execução

## Pré-requisitos

Databricks Free Edition com Serverless, SQL Warehouse disponível e permissão de criar schemas e tabelas no catálogo workspace. Use um ambiente de laboratório isolado.

## Primeira execução

Importe os dez notebooks como notebooks Databricks na mesma pasta. Execute 00, 01 e 02 nessa ordem, uma única vez para preparar a simulação. Execute 03 e 08. O 08 chama 04–07 por caminhos relativos. Execute 09 para criar as views.

## Dashboard

Crie um AI/BI Dashboard chamado Auditoria Contínua de Contas a Pagar. Use as views abaixo como datasets, com aliases SQL em português e CASE para traduzir classificações.

| View | Visualização |
|---|---|
| vw_executive_summary | Cartões |
| vw_risk_distribution | Pizza |
| vw_exceptions_by_test | Barras por teste e grupo |
| vw_exceptions_by_company | Barras empilhadas |
| vw_supplier_ranking | Ranking de fornecedores |
| vw_financial_exposure | Cartão de pagamentos em excesso |
| vw_audit_trend | Linha por execução |
| vw_investigation_queue | Tabela com filtros |

## Job

Crie continuous_accounts_payable_audit com tarefas data_quality (03) e audit_engine (08), dependência All succeeded, Serverless e concorrência máxima de uma execução. Agendamento sugerido: diariamente às 08h, America/Sao_Paulo. Teste com Run now. Atualize o Dashboard após a conclusão; se disponível, configure atualização agendada separada.

## Conferência

```sql
SELECT run_id, MAX(detected_at) AS data_execucao,
       COUNT(DISTINCT exception_id) AS total_excecoes,
       COUNT(DISTINCT test_id) AS testes_com_excecoes
FROM workspace.ap_audit.audit_history
GROUP BY run_id
ORDER BY data_execucao DESC;
```

Em caso de falha, abra Runs, examine a saída da tarefa e corrija o erro antes de usar Repair run. Não regenere a origem para corrigir uma falha do motor. Uma nova execução sobre a mesma origem tende a produzir as mesmas exceções.

## Publicação no GitHub

A documentação e as duas capturas do dashboard já estão organizadas neste pacote. Exporte os notebooks originais em formato Source e coloque-os em `notebooks/` (a pasta está inicialmente vazia). Não publique credenciais, dados corporativos, tokens nem códigos com segredos. Em um repositório GitHub novo, envie o **conteúdo** da pasta descompactada, mantendo `README.md` na raiz. Os caminhos relativos das imagens já estão configurados.

Mais detalhes: [Automação e orquestração](automacao.md).
