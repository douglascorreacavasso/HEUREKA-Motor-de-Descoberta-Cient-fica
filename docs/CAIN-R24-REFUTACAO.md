# HEUREKA 1.0.1 candidata — CAIN R24 na Refutação

A operação existente counterexamples calcula o baseline linear pré-especificado
com a divisão 75/25 original. Quando a tolerância falha e os dados são declarados
civis numéricos ou sintéticos (cain_scope), CAIN R24 real propõe combinações
de duas bases transformadas (quadrática, cúbica, valor absoluto, seno, tanh)
com intercepto e termo linear sobre x centrado/escalado. O receptor verifica
caminhos da gramática, posto/condicionamento, valores finitos, orçamentos e
limites. Baseline permanece idêntico, sem substituir hipóteses, nem causalidade.
Amostras pequenas ou métodos mal-condicionados permanecem inconclusivos.

O conjunto original de treino é subdividido deterministicamente 2/3 e 1/3.
CAIN escolhe por RMSE nessa validação interna; o teste original só dispara
investigação, nunca seleciona método. Sem dados prospectivos, relatório
hypotheses_only e nenhuma experiência de sucesso. Caso declare fonte prospectiva
independente distinta e forneça pares finitos separados, um único método já
selecionado é reajustado no treino original e confrontado com o conjunto novo.
Rejeita pares idênticos aos dados originais, fonte igual, extrapolação do domínio
de treino, amostra insuficiente, fonte/conteúdo prospectivo já usado no mesmo
perfil. Hashes de fonte/dados e protocolo ficam persistidos: mesma consulta usa
recibo anterior, não recalcula para procurar outro resultado. Independência é
declarada, não provada pelo código; não é preregistro externo, nem prova
científica. Tolerância candidata só passa quando todos os resíduos prospectivos
cabem no limite, baseline falha em pelo menos um ponto e RMSE é estritamente menor.
Reprodução interna reaplica caminho registrado; não confunde com reprodução
independente. Nenhum acesso a instrumentos, rede ou geração de comandos.

Exemplo de entrada da bancada 11: operation=counterexamples, tolerance positivo,
x/y correspondentes, cain_scope=synthetic (ou civil_numeric), source_id local,
cain_prospective={x:[...],y:[...],independent:true,source_id:"novo-id"}.
Sem prospectivo, propostas somente; sem cain_scope ou baseline aprovado, operação
anterior intacta. Não usar para aplicações perigosas, apostas ou finanças.

Grafo CAIN autêntico R17 incluído em R24, memórias em <banco-heureka>.cain24.sqlite,
separadas do SQLite de evidências. Registra pesos acerto/erro prospectivos
deduplicados e informa ordenação de ações futuras, sem alterar protocolo
congelado de reprodução. Não há pesos de rede neural treinados/fundidos.

Prova local: 72 testes, 69 aprovados e 3 nativos opcionais pulados; 5 novos
testes CAIN, 7 de regressão de métodos, API localhost e launcher oficial
python launcher.py --self-test-cain --db banco-novo.sqlite.
Fixture quadrática (100 dados de desenvolvimento, 31 prospectivos): baseline
31/31 contraexemplos prospectivos, RMSE 0.6339968928; candidato 0/31,
RMSE 1.02e-15; controle prospectivo deslocado falha e não muda seleção.
O mesmo perfil recusa reuso, preserva ambos resultados e comprova pesos
positivos/negativos e dedup. Isso demonstra o contrato numérico desta fixture,
não ganho universal, não garantia em dados reais.

Runtime e fonte 1.0.1 candidata; release.json 1.0.0 permanece histórico estável.
No PC nenhuma instalação registrada localizada. Embalagem preparada para incluir
o motor vendorizado, Node local necessário para CAIN (fallback preservado).
Não promover release ou substituir instalação sem prova.
