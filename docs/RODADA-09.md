# R09 — métodos científicos adicionais e intercâmbio
Versão candidata 0.8.0-alpha.2; preservar versões anteriores.

## Operações
| Bancada | Operação | Contrato e limitação |
|---|---|---|
| Hipóteses | Priorizar perguntas | Lacunas mensuráveis, heurística de extrapolação, dispersão residual e diversidade de amostra; não novidade. |
| Experimentos | Otimização | Ajuste quadrático no treino, previsão em candidatos dentro do domínio observado, RMSE reservado; ótimo previsto precisa confirmação. |
| Estatística | Incerteza | Bootstrap percentil da média, seed, orçamento computacional, hipótese IID explícita; não usar automaticamente em séries. |
| Refutação | Contraexemplos | Erros fora da tolerância registrada em dados reservados independentes do ajuste; não refutação universal. |
| Integrações | Exportar/importar pacote | Intercâmbio JSON versionado e verificado por SHA-256, sem acesso a outros bancos. A origem é autodeclarada e evidência importada não é validada. |

Estas operações são complementares às anteriores nas mesmas 24 bancadas, não quatro novos softwares especializados independentes. Selecionar operação na bancada; o campo JSON permite editar parâmetros. As operações de referência podem ser reproduzidas na bancada 13 (Reprodução). O contrato externo é documentado em EXCHANGE.md; conectores parceiros ainda não foram certificados.

## Evidência
54/57 testes locais aprovados, 3 nativos opt-in separados, 0 falhas. Os três nativos foram executados separadamente no protocolo R08. O navegador local não pôde iniciar: o binário Chromium não está completo e o download do Playwright foi bloqueado. Uma CI própria de navegador realiza regressão das 24 operações, testes das quatro novas operações e intercâmbio, guardando capturas reais.

## Correção de interoperabilidade
CI Chromium 50719703823: 24/24 anteriores e quatro novas operações executadas; importação de pacote falhou porque o navegador normalizou números do payload e alterou a representação usada pelo hash. O formato candidato foi corrigido para payload_json canônico opaco (preserva 1.0 e inteiros maiores que 2^53). Acrescentado teste de roundtrip JSON/JavaScript; repetir a CI GUI antes da aprovação final.
