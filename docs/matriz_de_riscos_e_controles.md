# Matriz de riscos e controles

Os controles abaixo são objetivos esperados, não controles cuja eficácia tenha sido comprovada.

| Regra | Risco | Controle esperado / lógica de detecção | Criticidade |
|---|---|---|---|
| AP-001 | Cadastro duplicado | Documento fiscal normalizado associado a mais de um fornecedor | Alta |
| AP-002 | Desvio de pagamentos | Conta bancária ativa compartilhada por fornecedores com documentos distintos | Crítica |
| AP-003 | Pagamento a inativo | Pagamento realizado após início da inatividade | Alta |
| AP-004 | Alteração bancária indevida | Pagamento à conta alterada em até sete dias após alteração | Crítica |
| AP-005 | Compra sem autorização | Nota que exige pedido sem pedido aprovado correspondente | Alta |
| AP-006 | Pagamento sem recebimento | Pagamento sem recebimento aceito até a data do pagamento, quando exigido | Alta |
| AP-007 | Divergência de valores | Confronto agregado de pedido, recebimento e nota, tolerância de 1% | Alta |
| AP-008 | Nota duplicada | Mesmo fornecedor, empresa, número normalizado e série | Alta |
| AP-009 | Pagamento sem aprovação | Ausência de aprovação financeira ou preliminar exigida antes do pagamento | Crítica |
| AP-010 | Violação de alçada | Valor aprovado acima do limite, limite ausente ou empresa incompatível | Alta |
| AP-011 | Conflito de funções | Coincidência entre criador, aprovador e liberador conforme registros disponíveis | Crítica |
| AP-012 | Fracionamento | Pedidos inferiores a R$ 10 mil, agrupados por empresa, fornecedor, solicitante e categoria em sete dias, total superior a R$ 10 mil | Alta |
| AP-013 | Duplicidade exata | Pagamentos com mesma empresa, fornecedor, nota, parcela, moeda e valor | Crítica |
| AP-014 | Duplicidade aproximada | Mesmo fornecedor, empresa, moeda e parcela; números normalizados distintos, similaridade mínima de 90%, diferença de até R$ 0,05 e três dias | Alta |
| AP-015 | Pagamento excedente | Soma paga por nota superior ao valor da nota | Alta |
| AP-016 | Liberação fora do horário | Pagamento liberado fora de 08h–18h, horário de São Paulo | Média |

A confirmação de cada ocorrência requer análise documental. Os parâmetros são didáticos e devem ser calibrados para políticas reais.
