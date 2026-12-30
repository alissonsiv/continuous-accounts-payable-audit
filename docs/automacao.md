# Automação e orquestração

[Voltar ao README](../README.md) · [Arquitetura](arquitetura.md)

A automação centraliza em uma execução recorrente a aplicação das regras e publicação de resultados. Não exige um orquestrador externo, serviços adicionais ou uma camada de ingestão artificialmente complexa.

![Fluxo de execução automatizada](../assets/fluxo_automatizado.png)

## 1. DAG — dependência entre tarefas

| Configuração | Valor de referência |
|---|---|
| Job | continuous_accounts_payable_audit |
| Tarefa inicial | data_quality — 03_data_quality |
| Tarefa dependente | audit_engine — 08_audit_engine |
| Run if | All succeeded |
| Compute | Serverless |
| Concorrência máxima sugerida | 1 |
| Frequência sugerida | Diária, 08h00, America/Sao_Paulo |

A dependência dirigida 03 → 08 é o DAG (grafo acíclico dirigido). A segunda tarefa inicia somente após a primeira terminar com sucesso técnico. O teste manual via Run now foi relatado como concluído com sucesso; a frequência e a concorrência são parâmetros de referência, não configurações verificadas no workspace.

## 2. Data Quality

O notebook 03 verifica disponibilidade das fontes, integridade de chaves, campos obrigatórios, relacionamentos entre tabelas, consistência de datas, valores, status e logs. Essas verificações ajudam a evitar que um problema na população seja confundido com uma falha de controle.

Na implementação documentada, o diagnóstico é informativo. All succeeded verifica o estado da tarefa, não a qualidade semântica dos dados. Para tornar a qualidade bloqueante futuramente, o notebook precisaria avaliar limites definidos e lançar erro explícito diante de uma violação crítica; isso não está demonstrado nesta versão.

## 3. Motor de auditoria

A tarefa audit_engine centraliza os módulos de risco. A invocação abaixo é o padrão de organização do projeto, com um comando por célula em notebooks da mesma pasta:

```python
%run ./04_supplier_audit
```
```python
%run ./05_procurement_audit
```
```python
%run ./06_internal_controls_audit
```
```python
%run ./07_payment_audit
```

O `%run` executa os notebooks no contexto do chamador; assim, o 08 pode trabalhar com os resultados produzidos pelos quatro módulos. Não se trata de quatro execuções isoladas em Jobs nem de paralelização das tarefas.

Cada regra usa as fontes necessárias (por exemplo, notas, pagamentos, cadastros, aprovações) para cruzar chaves, filtrar condições e agregar transações. O resultado é uma população de exceções, padronizada em um schema comum. A união por nome de coluna (unionByName), o agrupamento e a identificação determinística permitem consolidar as detecções. As transformações Spark definem planos de execução; ações como contagens e gravações materializam o processamento.

A identificação de uma ocorrência é derivada do código do teste e da referência, por SHA-256. A execução do motor possui seu próprio run_id (UUID) e horário detected_at. O ID de execução do motor não deve ser confundido com o identificador nativo do Lakeflow Job.

Veja [dicionário](dicionario_de_dados.md) e [matriz das regras](matriz_de_riscos_e_controles.md).

## 4. Pontuação e persistência

O motor atribui pontos pela criticidade de origem e um adicional pelo valor aplicável, limitado a 100. O nível de risco final deriva do score. Exemplo: uma regra alta (60 pontos) com valor de R$ 75 mil recebe 10 pontos adicionais, totalizando 70 (alto).

![Pontuação de risco](../assets/risk_scoring.png)

| Tabela | Escrita | Objetivo |
|---|---|---|
| audit_exceptions | overwrite | Disponibilizar exceções atuais |
| audit_history | append | Preservar ocorrências de execuções anteriores |
| audit_summary | overwrite | Disponibilizar indicadores agregados atuais |

A combinação permite analisar o estado mais recente e consultar o histórico. Não significa que uma exceção recorrente seja um novo evento financeiro: o mesmo exception_id pode reaparecer em vários runs. Conte por execução e diferencie recorrência de novas ocorrências.

As gravações são feitas em tabelas distintas, sem transação única entre elas. Uma falha intermediária ou reprocessamento pode deixar resultados inconsistentes ou duplicar registros históricos. Idempotência (por exemplo, MERGE por run_id e exception_id) é uma evolução recomendada, não uma funcionalidade concluída.

## 5. Verificação de processamento

Após o Job concluir, consulte o histórico para verificar a identificação da execução, o horário e a quantidade de exceções distintas:

```sql
SELECT
    run_id,
    MAX(detected_at) AS data_execucao,
    COUNT(DISTINCT exception_id) AS total_excecoes,
    COUNT(DISTINCT test_id) AS testes_com_excecoes
FROM workspace.ap_audit.audit_history
GROUP BY run_id
ORDER BY data_execucao DESC;
```

Para verificar repetição no histórico dentro de um mesmo run:

```sql
SELECT run_id, exception_id, COUNT(*) AS registros
FROM workspace.ap_audit.audit_history
GROUP BY run_id, exception_id
HAVING COUNT(*) > 1;
```

São consultas operacionais sugeridas. O histórico atual registra exceções, portanto uma execução sem achados não aparecerá nessa consulta; para comprovar a execução de todos os testes, consulte o Job e evolua para uma tabela de log por run/teste. A validação visual do motor e a comparação com a ground truth não equivalem a uma garantia automática de cobertura ou qualidade.

## 6. Operação e tratamento de falhas

1. Abra o Job e confira a execução em Runs.
2. Se Failed, identifique a tarefa que falhou e leia o Output/erro.
3. Corrija a causa (caminhos de notebooks, colunas, tipos, permissões ou dados, conforme o erro observado).
4. Antes de repetir a gravação, verifique se parte das tabelas já foi escrita; avalie duplicidade de histórico.
5. Use Repair run quando adequado, ou realize nova execução controlada.
6. Confirme os resultados persistidos e atualize o dashboard.

A origem não deve ser regenerada para corrigir falhas da automação. A concorrência máxima de uma execução é recomendada para reduzir conflitos de overwrite e append. O agendamento do dashboard deve ocorrer após a conclusão esperada do Job, mas não constitui dependência garantida: em caso de falha, o painel pode continuar exibindo resultados anteriores.

## 7. O que ainda seria necessário em produção

- Ingestão ou acesso a fontes atualizadas e confiáveis, com janela temporal definida.
- Identidade de execução com privilégios mínimos; autorização para gravar somente na saída de auditoria.
- Critérios bloqueantes de qualidade, logs de execução inclusive sem exceções e alertas de falha.
- Idempotência e controle da publicação de resultados consistentes.
- Versionamento dos notebooks, regras e parâmetros, e calibração das regras com políticas reais.
- Gestão de casos com responsável, evidências e estados persistentes.
- Proteção de dados sensíveis; nenhuma transação de produção deve ser publicada em GitHub público.

Esses itens são caminhos de evolução, não dependências extras exigidas para este laboratório. O objetivo atual é demonstrar o ciclo de auditoria contínua com os recursos nativos do Databricks.
