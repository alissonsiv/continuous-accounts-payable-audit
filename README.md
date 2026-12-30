# Automação de Auditoria Contínua de Contas a Pagar

Projeto de automação de auditoria contínua desenvolvido com Databricks. Executa **16 regras de auditoria** sobre dados sintéticos, consolida exceções, calcula prioridades de investigação e publica indicadores em um dashboard gerencial.


## Resultados observados

| Indicador | Resultado |
|---|---:|
| Exceções identificadas | 84 |
| Exceções críticas | 9 |
| Fornecedores sinalizados | 18 |
| Empresas afetadas | 5 |
| Testes com exceções | 16 |
| Pagamentos em excesso | R$ 100,87 mil (aprox.) |

## Arquitetura da solução

![Fluxo da solução de auditoria contínua](assets/arquitetura.png)

O schema `workspace.ap_source` reúne os dados sintéticos que os notebooks de auditoria consultam em modo de leitura. A cada execução, o Lakeflow Job inicia o diagnóstico de qualidade (03). Quando essa tarefa termina com sucesso, o motor de auditoria (08) executa os módulos 04–07, consolida as exceções, calcula a pontuação de risco e grava os resultados em `workspace.ap_audit`.

O notebook 09 cria oito views SQL sobre essas tabelas de resultados. O AI/BI Dashboard consulta essas views para apresentar os indicadores e apoiar as investigações da Auditoria Interna.

[Arquitetura detalhada](docs/arquitetura.md)

## Funcionamento da automação

![Etapas de execução automatizada](assets/fluxo_automatizado.png)

O Job `continuous_accounts_payable_audit` opera com duas tarefas sequenciais e dependência **All succeeded**, utilizando computação Serverless.

| Etapa | Mecanismo técnico |
|---|---|
| Disparo | Run now ou agendamento diário configurável |
| Qualidade | Leitura das tabelas; diagnóstico de chaves, campos, relacionamentos, datas, valores e logs |
| Execução | Notebook 08 carrega 04–07 via `%run` no mesmo contexto; regras em SQL e PySpark |
| Consolidação | DataFrames padronizados, união por nome de coluna, agrupamento e identificação determinística |
| Priorização | Risk Scoring de 0 a 100, com classificação por criticidade e exposição financeira |
| Persistência | `audit_exceptions` e `audit_summary` em overwrite; `audit_history` em append |
| Rastreabilidade | Identificação da execução, horário da detecção, código da regra e identificador da exceção |
| Visualização | Views SQL consultam as tabelas atualizadas; atualização do dashboard é separada do Job |


## Dashboard

### Visão Executiva

![Visão Executiva](assets/dashboard_visao_executiva.png)

### Análise de Riscos

![Análise de Riscos](assets/dashboard_analise_de_riscos.webp)

## Cobertura dos testes

A população planejada contém cinco empresas, 2.000 fornecedores, 50.000 notas fiscais e 100.000 pagamentos antes da simulação, além de pedidos, recebimentos, aprovações e logs.

![Distribuição da criticidade inerente das regras](assets/distribuicao_criticidade.png)

O gráfico acima descreve **a criticidade das 16 regras**, não o nível de risco das 84 exceções. A classificação das exceções depende também do Risk Scoring.

![Modelo de pontuação de riscos](assets/risk_scoring.png)

A pontuação é uma heurística para triagem; não representa probabilidade de fraude. Consulte a [matriz com as 16 regras](docs/matriz_de_riscos_e_controles.md) e a [metodologia](docs/metodologia_de_auditoria.md).

## Tecnologias

| Tecnologia | Papel no projeto |
|---|---|
| Databricks Free Edition | Plataforma de desenvolvimento e execução |
| Python / PySpark | Processamento e consolidação dos resultados |
| Spark SQL | Cruzamentos, agregações e testes de auditoria |
| Delta Lake | Persistência das exceções, histórico e resumo |
| Unity Catalog | Organização e segregação dos dados |
| Lakeflow Jobs | Orquestração das tarefas e agendamento |
| Databricks AI/BI Dashboards | Monitoramento e exploração dos resultados |

## Como reproduzir

1. Exporte os dez notebooks originais (00–09) do Databricks em formato source e adicione-os à pasta `notebooks/`. O pacote de documentação não contém os códigos originais.
2. No Databricks, importe os notebooks na mesma pasta e verifique permissões e parâmetros de ambiente.
3. Execute 00, 01 e 02 para preparar os dados; execute 03, 08 e 09 para validar, auditar e configurar as views.
4. Configure o Job e teste com Run now. Crie ou atualize o dashboard.
5. Publique os arquivos no GitHub, observando que apenas dados sintéticos e imagens autorizadas devem ser compartilhados.

## Documentação

- [Arquitetura da solução](docs/arquitetura.md)
- [Automação e orquestração](docs/automacao.md)
- [Dicionário de dados](docs/dicionario_de_dados.md)
- [Matriz de riscos e controles](docs/matriz_de_riscos_e_controles.md)
- [Metodologia de auditoria](docs/metodologia_de_auditoria.md)
- [Manual de execução](docs/manual_de_execucao.md)

