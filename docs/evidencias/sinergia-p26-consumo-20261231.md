# Evidência de consumo condicional HEUREKA — SINERGIA P26

O consumidor civil 2×2 de estudos exclusivamente sintéticos utilizou `compare(observed,candidates)` da fonte HEUREKA no MOTRIZ: `motores/heureka/1.0.0/fonte/heureka/core.py` blob cacaf1463a0ffb0fa3306f3d52ec59297a867fdc. O módulo retorna RMSE, ranking e limite não causal.

Divisão por bloco experimental predefinida, 75/25, sem sobreposição. Candidato de referência: combinado esperado 10+01−00, calculado pelos três valores de bloco reservado. Alternativa: referência mais interação média calculada apenas no treino. Alvo observado reservado: 11. Essa é uma previsão condicional com os três valores reservados disponíveis, não previsão antes de toda observação ou identificação causal. O oráculo independente OLS confirmou os contrastes, e o teste unitário holdout confirmou redução de RMSE para interação forte conhecida. Inferência separada por t/Holm sobre blocos completos predefinidos; resultado holdout não selecionou hipótese. A falta de dados não é zero; recusa ou exclusão explícita.

QA consumidor 30/30 unitários e 9/9 smoke oculto. 200 estudos sintéticos, cenários de nulo/aditivo/positivo/negativo e 50 sementes comuns. Um falso positivo em cada cenário nulo/aditivo, preservado como evidência; não constitui garantia de descoberta. Não houve treinamento de modelo, alteração de HEUREKA, registro em base real, dado de pessoa ou intervenção externa.

Manifesto consumidor: c6da1545c385f1bfac075166c5acb9705b6f425814d415a5089e145ff2c78cb2. Somente evidência de reuso e limites, sem código/ativos do novo programa.
