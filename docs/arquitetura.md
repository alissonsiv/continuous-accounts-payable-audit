# Arquitetura técnica

[Voltar ao README](../README.md)

![Arquitetura da auditoria contínua](../assets/arquitetura.png)

## 1. Separação de responsabilidades

| Camada | Escopo | Execução |
|---|---|---|
| Preparação | Geração das 12 tabelas de origem e inserção dos 16 cenários conhecidos (ground truth) | Inicial, fora do Job |
| Processamento | Diagnóstico de qualidade, 16 regras e consolidação | Job 03 → 08 |
| Armazenamento | Resultados Delta em schema segregado | A cada execução do motor |
| Consumo | Oito views SQL, dashboard e análise pelo auditor | Views configuradas inicialmente; consultas atualizadas separadamente |

A origem `workspace.ap_source` representa um ERP simulado. A saída `workspace.ap_audit` concentra os resultados analíticos. Os testes não alteram as transações de origem. Evita-se recriar a massa sintética em cada ciclo, preservando a população de referência.

## 2. Inventário de notebooks

| Notebook | Responsabilidade | Momento |
|---|---|---|
| 00_environment_setup | Configuração do ambiente e parâmetros | Preparação |
| 01_generate_data | Geração da população sintética | Preparação |
| 02_simulate_anomalies | Inserção de cenários e ground truth | Preparação |
| 03_data_quality | Verificações de qualidade | Tarefa 1 |
| 04_supplier_audit | AP-001 a AP-004 | Motor |
| 05_procurement_audit | AP-005 a AP-008 | Motor |
| 06_internal_controls_audit | AP-009 a AP-012 | Motor |
| 07_payment_audit | AP-013 a AP-016 | Motor |
| 08_audit_engine | Executa os quatro grupos via %run, consolida, pontua e grava | Tarefa 2 |
| 09_reporting | Cria views SQL para consumo analítico | Configuração inicial |

Os módulos 04–07 são chamados pelo notebook 08, não são quatro tarefas independentes no Job. Isso mantém as variáveis e DataFrames disponíveis no contexto do motor.

## 3. Persistência e consumo

| Objeto | Tipo | Comportamento |
|---|---|---|
| audit_exceptions | Tabela Delta | Fotografia da execução mais recente; overwrite |
| audit_history | Tabela Delta | Histórico acumulado de exceções; append |
| audit_summary | Tabela Delta | Agregação por execução, grupo, teste e criticidade; overwrite |
| vw_executive_summary | View SQL | Indicadores gerenciais |
| vw_risk_distribution | View SQL | Distribuição por nível de risco |
| vw_exceptions_by_test | View SQL | Exceções por teste |
| vw_exceptions_by_company | View SQL | Exceções por empresa |
| vw_supplier_ranking | View SQL | Ranking de fornecedores |
| vw_financial_exposure | View SQL | Excesso de pagamento |
| vw_audit_trend | View SQL | Evolução por execução |
| vw_investigation_queue | View SQL | Fila analítica de investigação |

As views consultam as tabelas persistidas sem exigir uma nova execução de 09 em cada ciclo. O dashboard, contudo, precisa executar ou atualizar suas consultas para apresentar o estado mais recente.

## 4. Segregação de acesso em produção

A arquitetura é compatível conceitualmente com menor privilégio: leitura (SELECT) apenas nas fontes autorizadas, criação e escrita no schema exclusivo de auditoria e leitura das views pelos consumidores. A criação de schemas, tabelas, Jobs e dashboards depende das permissões efetivamente atribuídas pela organização. Essa segregação é uma proposta de desenho, não uma evidência de permissões configuradas em produção.

Em um ambiente real, a fonte viria de tabelas ou views disponibilizadas pela área responsável. A geração de dados e a injeção de anomalias ficariam restritas ao laboratório.

[Detalhes da automação](automacao.md) · [Manual de execução](manual_de_execucao.md)
