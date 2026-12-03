# SIMULADO A - Respostas modelo (nota 2,0 em cada)

---

## 1. Identificador verdadeiro e unicidade global

Um identificador verdadeiro tem tres propriedades: cada identificador esta associado a no maximo uma entidade; cada entidade possui no maximo um identificador exclusivo; e um identificador nunca muda de entidade, ou seja, nao pode ser reutilizado para identificar outra.

A estrategia adequada para o cenario descrito e a de **espaco de nomes vasto**. Como os sensores sao criados de forma independente por varias fabricas e sem nenhuma coordenacao central, cada fabrica precisa conseguir sortear um valor dentro de um conjunto tao grande que a probabilidade de colisao seja desprezivel, sem consultar ninguem.

Por que as demais nao servem:

- **Centralizada**: exigiria que cada fabrica consultasse um servidor unico a cada identificador gerado. Isso cria ponto unico de falha, gargalo de escalabilidade e problemas de consistencia. Foi exatamente o que inviabilizou o arquivo HOSTS.TXT da ARPAnet.
- **Hierarquica**: funciona (e o caso do endereco MAC, em que a IEEE garante os 3 bytes do fabricante e o fabricante garante os 3 bytes do dispositivo), mas pressupoe uma autoridade central delegando faixas a cada fabrica. O enunciado diz explicitamente que nao ha coordenacao central, entao essa premissa nao se sustenta.

Para uso como chave primaria em banco relacional, a versao correta e o **UUID v7**. Seus 48 primeiros bits sao um timestamp Unix, de modo que os identificadores sao ordenaveis cronologicamente. Isso faz com que chaves novas ocupem paginas proximas no indice em arvore B+, favorecendo a insercao sequencial e evitando fragmentacao e divisao de paginas. O UUID v4, com 122 bits aleatorios, espalha as insercoes por todo o indice e provoca justamente esse problema. Observacao: se esses identificadores fossem expostos publicamente, o v4 seria preferivel, porque o v7 revela o momento aproximado da criacao do registro.

---

## 2. SOAP x REST

**Passos e componentes da abordagem SOAP:**

1. Descrever a interface do servico em **WSDL**, uma gramatica XML composta por tres partes principais: `types` (estrutura e conteudo dos dados das mensagens), `message` / `operation` / `portType` (as operacoes abstratas que poderao ser executadas) e `binding` / `port` / `service` (mapeamento das operacoes para o protocolo de transporte e localizacao do servico).
2. Publicar essa descricao em um repositorio **UDDI**, para que os clientes possam localiza-la.
3. O cliente consulta o UDDI, obtem o documento WSDL e passa a invocar as operacoes trocando mensagens **SOAP**: envelopes XML formados por `Envelope` (elemento raiz), `Header` (opcional, para roteamento, seguranca e coordenacao), `Body` (a chamada remota em si) e `Fault` (opcional, para erros). O transporte pode ser HTTP, SMTP ou JMS, de forma sincrona ou assincrona.

**Passos e componentes da abordagem REST:**

1. Modelar os **recursos** e identificar cada um por uma **URI** hierarquica, no formato `scheme://host:port/path?queryString#fragment`, usando substantivos, plural para colecoes, letras minusculas, kebab-case e versao da API na URI.
2. Definir as operacoes pelos **verbos HTTP**: GET para obter, POST para criar, PUT para atualizar e DELETE para remover. GET, PUT e DELETE sao idempotentes e GET e seguro.
3. Negociar o formato pelos cabecalhos **Content-Type** (formato enviado) e **Accept** (formato desejado na resposta), tipicamente JSON.
4. Comunicar o resultado pelos **codigos de estado do HTTP**: 200 OK, 201 CREATED, 400 BAD REQUEST, 401 UNAUTHORIZED, 404 NOT FOUND, 405 METHOD NOT ALLOWED.
5. Manter a comunicacao **stateless**: cada requisicao traz todas as informacoes necessarias e o servidor nao guarda contexto entre pedidos.

**Diferencas principais:** o SOAP e uma chamada de procedimento remoto e foca na diversidade de **operacoes**, usando o HTTP apenas como meio de transporte das mensagens. O REST foca na diversidade de **recursos** e usa o HTTP como parte fundamental da logica da aplicacao.

**Beneficios do REST para quem consome o servico:** dispensa WSDL, UDDI e geracao de stubs; usa JSON, bem menos verboso que XML; aproveita cache, proxies e os codigos de status da propria web; e qualquer cliente HTTP consegue consumir o servico sem ferramental especifico.

---

## 3. Algoritmo de Cristian

    theta = [(T1 - T0) + (T2 - T3)] / 2
          = [(10:24:08 - 10:24:00) + (10:24:10 - 10:24:04)] / 2
          = (8 s + 6 s) / 2
          = 7 s

O relogio de C esta 7 segundos atrasado e deve passar a marcar **10:24:11**.

A divisao por dois existe porque o algoritmo supoe que o atraso de ida e aproximadamente igual ao de volta. E por isso que ele e chamado de probabilistico: se a rede for assimetrica ou tiver jitter, o ajuste carrega erro. Usar apenas T2 seria a abordagem simplista, que ignora a latencia da rede e o tempo de processamento no servidor.

**Por que a correcao nao pode ser aplicada de uma so vez:** se o relogio estiver adiantado e for puxado de volta num salto, o tempo passa a andar para tras. Eventos novos recebem carimbos de tempo menores que eventos antigos, o que inverte a ordem percebida dos acontecimentos e quebra tudo que depende dessa ordem: o make recompilando (ou deixando de recompilar) arquivos, o ordenamento de registros no syslog, a expiracao de conteudo em cache e a validade de certificados digitais. O relogio precisa ser monotonico.

**Como se faz a correcao gradual:** altera-se o quanto o sistema operacional soma ao relogio a cada interrupcao do temporizador. Num timer que gera 100 interrupcoes por segundo, o relogio normal soma 10 ms a cada interrupcao. Um relogio adiantado passa a somar 9 ms, andando mais devagar; um relogio atrasado passa a somar 11 ms, andando mais rapido. A correcao acontece aos poucos, ate alcancar o horario correto, sem nunca retroceder.

---

## 4. Relogios logicos

### a) Relogio de Lamport

Regras: evento local e envio incrementam (`Li = Li + 1`); o envio anexa `t = Li`; a recepcao faz `Lj = max(Lj, t) + 1`.

| Processo | | | | |
|---|---|---|---|---|
| P1 | a = 1 | b = 2 | c = 3 | d = 4 |
| P2 | e = 2 | f = 3 | g = 4 | h = 5 |
| P3 | i = 1 | j = 2 | k = 5 | |

Os pontos de atencao sao as recepcoes: e = max(0,1)+1 = 2, f = max(2,2)+1 = 3, c = max(2,2)+1 = 3, k = max(2,4)+1 = 5 e h = max(4,4)+1 = 5.

### b) Relogio vetorial, ordem (P1, P2, P3)

Regras: evento local incrementa a propria posicao; o envio anexa uma copia do vetor; a recepcao faz `Vj[k] = max(Vj[k], Vmsg[k])` para todo k diferente de j, e depois `Vj[j] = Vj[j] + 1`.

| Processo | | | | |
|---|---|---|---|---|
| P1 | a = (1,0,0) | b = (2,0,0) | c = (3,0,2) | d = (4,0,2) |
| P2 | e = (0,1,1) | f = (2,2,1) | g = (2,3,1) | h = (4,4,2) |
| P3 | i = (0,0,1) | j = (0,0,2) | k = (2,3,3) | |

### c) Relacao entre j e f

V(j) = (0,0,2) e V(f) = (2,2,1). Comparando posicao a posicao:

- Para j -> f seria preciso que todas as posicoes de V(j) fossem menores ou iguais as de V(f). Na terceira posicao, 2 <= 1 e falso.
- Para f -> j seria preciso o inverso. Na primeira posicao, 2 <= 0 e falso.

Como nenhum vetor e menor ou igual ao outro em todas as posicoes, os eventos sao **concorrentes (j || f)**: nenhum causou o outro.

O relogio de Lamport levaria a conclusao errada. L(j) = 2 e L(f) = 3, entao L(j) < L(f), o que sugere que j precede f. Lamport garante apenas que `a -> b` implica `L(a) < L(b)`; a reciproca nao vale. Por isso ele estabelece somente uma ordem parcial e nao distingue concorrencia de causalidade. Ja no relogio vetorial vale a equivalencia completa: `a -> b` se e somente se `V(a) < V(b)`.

---

## 5. Exclusao mutua com 12 processos sujeitos a falha

Como o risco principal e a queda de processos, o algoritmo escolhido e o **descentralizado**, que e o unico da lista tolerante a falhas. Nele o recurso e replicado N vezes e cada replica possui seu proprio coordenador. O processo que deseja entrar na secao critica envia o pedido a todos os coordenadores e so ingressa se obtiver a maioria dos OK, isto e, `respostas > N/2`. Assim, a queda de alguns coordenadores nao paralisa o sistema. Se a maioria responder NOK, o processo avisa os coordenadores que deram OK que nao ganhou o acesso, espera um tempo aleatorio e tenta novamente.

O custo dessa escolha e de `3 x m x k` mensagens, sendo k o numero de tentativas, com atraso de `2 x m`. A desvantagem conhecida e a postergacao indefinida (starvation), pois um processo pode perder a disputa varias vezes seguidas, alem da baixa eficiencia.

Por que as demais nao servem neste cenario:

- **Centralizado**: e o mais barato, com 3 mensagens por entrada e saida e atraso de 2 mensagens, mas o coordenador e ponto unico de falha.
- **Token ring**: custa de 1 ate infinitas mensagens, com atraso de 0 ate n-1, e quebra quando um processo do anel falha. Alem disso, a perda do token e dificil de detectar.

**Por que o distribuido de Ricart & Agrawala e pior que o centralizado:** ele exige `2 x (n-1)` mensagens por entrada e saida, o que com 12 processos da 22 mensagens, e atraso de `2 x (n-1)`. Pior do que o custo, porem, e o fato de depender do OK de **todos** os demais processos para entrar na secao critica. Basta que um unico processo falhe para que ninguem mais consiga entrar. Ou seja, trocou-se um unico ponto de falha por n pontos de falha, e ainda com muito mais mensagens.
