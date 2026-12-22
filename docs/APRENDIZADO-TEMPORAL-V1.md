# HEUREKA: comparação de hipóteses temporais com aprendizado

Na bancada **Temporal**, selecione **Comparar hipóteses adaptativas
(experimental)**. Série regular de 80 a 4.096 observações, modo local
fallback. Também exposta em `/api/run` com `bench=6` e
`data.operation="temporal_adaptive"`. O método AR-ridge padrão continua
inalterado; a nova operação não seleciona um método de produção.

O motor compara persistência, média móvel curta, tendência limitada e
AR-ridge. Cada etapa prevê um ponto e somente depois usa o observado
para reduzir pesos dos métodos com maior erro recente. Há mistura mínima
para evitar colapso prematuro. É aprendizado online de quatro pesos,
não rede neural ou inferência causal. Até cinco resultados anteriores
podem fornecer um prior de influência limitada; IDs e relações
`prior_temporal` ficam no grafo de proveniência e na trilha local.
O grafo rejeita reuso exato da série que será avaliada, mesmo via ancestral.
Não detecta duas séries apenas semelhantes ou transformadas.

## Teste com baseline forte

Duas famílias sintéticas para obter priors; três famílias sintéticas
diferentes e a série histórica Sunspots já existente no repositório para
avaliação separada. Ajuste AR no prefixo de cada série; comparação na
última quarta parte, previsão um passo à frente com observações passadas.
Também há controle por alteração de dado futuro e teste HTTP real.

| Série de avaliação | RMSE AR-ridge | RMSE combinação adaptativa |
|---|---:|---:|
| Deriva quadrática | 0,00479 | 0,00721 |
| Oscilação amortecida | 0,000003 | 0,01342 |
| Mudanças em degraus | 0,62182 | 0,70124 |
| Sunspots (histórico) | 22,84739 | 25,83420 |

A combinação **não venceu o AR-ridge em nenhuma das quatro séries**
e por isso permanece apenas comparativa. Não demonstra aumento de precisão
científica, benefício em outros domínios ou previsão causal/multipasso.
O RMSE é na unidade de cada série e não deve ser promediado entre elas.
