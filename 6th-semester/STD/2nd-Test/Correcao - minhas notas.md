# Correcao das minhas respostas

**Simulado A: 6,3** | **Simulado B: 7,3** | Media: 6,8 (Avaliacao 1 foi 6,0)

| | Simulado A | nota | Simulado B | nota |
|---|---|---|---|---|
| Q1 | nomes / UUID | 1,0 | DNS | 2,0 |
| Q2 | SOAP x REST | 1,5 | relogio vetorial | 1,3 |
| Q3 | Cristian | 1,0 | Bully | 1,4 |
| Q4 | relogios logicos | 1,8 | tolerancia a falhas | 1,4 |
| Q5 | exclusao mutua | 1,0 | seguranca | 1,2 |

## O que foi muito bem

- **A4**: Lamport e vetorial corretos evento por evento, sem nenhum erro. Era a questao mais dificil.
- **B1**: completa, os quatro itens do enunciado respondidos.
- **B2**: a comparacao dos vetores foi demonstrada posicao a posicao, do jeito certo.

## Erros conceituais a corrigir

**A3 (o que mais custou).** Li "nao deve ser corrigido de uma so vez" como "nao adianta corrigir uma unica vez, porque o drift volta". A pergunta era por que nao se deve dar um salto no relogio: porque o tempo andaria para tras e inverteria a ordem percebida dos eventos. Faltou tambem a correcao gradual (9 / 10 / 11 ms por interrupcao). O NTP em modo simetrico que citei e sincronizacao entre servidores, nao tem relacao com a pergunta.

**A1.** Escolhi hierarquica com MAC Address. O enunciado dizia "varias fabricas, de forma independente, sem nenhuma coordenacao central", e hierarquica exige exatamente uma autoridade central (a IEEE) distribuindo faixas. A resposta e espaco de nomes vasto. E me contradisse: escolhi hierarquica e logo depois usei UUID v7, que e espaco de nomes vasto.

**B2.** Respondi difusao seletiva com ordem total. O mecanismo esperado era relogio vetorial: o Lamport ordena as operacoes, mas nao detecta que as escritas foram concorrentes, que e justamente o que a resolucao de conflito em primario-primario precisa.

**B3.** A mensagem ELEICAO vai somente para os processos de identificador MAIOR, nao para todos. E faltou dizer que P3 desiste ao receber OK.

**B5.** "O humano ser o elo fraco" e diagnostico, nao mecanismo de protecao. Faltou controle de acesso com minimo privilegio, duplo fator e auditoria.

## O padrao que se repete desde a Avaliacao 1

A resposta esta certa, mas algum pedido explicito do enunciado fica sem resposta.

- **A5** pedia justificar por numero de mensagens, atraso E comportamento diante de falhas. Respondi so falhas. Faltou o 2(n-1), faltou descartar o token ring e faltou o criterio da maioria (> N/2).
- **A4c** pedia COMPARAR os relogios de j e f. Afirmei que sao concorrentes sem mostrar (0,0,2) contra (2,2,1).
- **B4** pedia os tres numeros JUSTIFICANDO. Vieram so as tres formulas.
- **B5** pedia os tres termos APLICADOS AO CASO. Vieram tres definicoes de dicionario. E exatamente o erro que zerou a Q1 da Avaliacao 1.

## Regra para a prova

Ao terminar cada questao, reler o enunciado e conferir se cada verbo (justifique, compare, aplique, descreva, indique) tem um paragrafo correspondente na resposta.
