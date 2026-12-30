# Metodologia de auditoria

1. Preparar população sintética e cenários conhecidos.
2. Verificar disponibilidade, chaves, campos obrigatórios, integridade referencial, valores, datas, status, empresas e consistência dos logs.
3. Aplicar as 16 regras à população disponível.
4. Comparar referências detectadas com ground_truth, usando os relacionamentos necessários entre notas, pagamentos, pedidos e aprovações.
5. Consolidar exceções, preservar evidências e atribuir prioridade.
6. Disponibilizar resultados e investigar ocorrências.

## Pontuação

| Criticidade | Pontos base |
|---|---:|
| Crítica | 80 |
| Alta | 60 |
| Média | 40 |
| Demais | 20 |

Adicional financeiro: 20 pontos para valores a partir de R$ 100 mil; 10 a partir de R$ 50 mil; 5 a partir de R$ 10 mil; zero nos demais casos. Pontuação final = mínimo entre 100 e a soma dos componentes. Nível crítico a partir de 80, alto a partir de 60, médio a partir de 40 e baixo abaixo de 40.

A pontuação é heurística de priorização, não probabilidade de fraude. Valores de testes diferentes podem representar a mesma operação. O indicador financeiro do painel considera apenas AP-015, sem caracterizar perda confirmada.

## Validação

A ground truth contém um cenário por regra, não um inventário exaustivo de irregularidades. A presença de exceções nos 16 testes não prova a detecção dos 16 cenários. A célula final do motor apresenta conferência visual de tabelas e indicadores, sem impor critérios automáticos de aprovação.
