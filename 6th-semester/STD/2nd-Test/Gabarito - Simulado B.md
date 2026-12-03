# SIMULADO B - Respostas modelo (nota 2,0 em cada)

---

## 1. DNS: resolucao de nomes e redundancia

**Resolucao recursiva:** o servidor que recebe a consulta assume todo o trabalho. Ele segue todas as referencias, consultando os servidores responsaveis por cada subdominio, ate obter a resposta final, e entao devolve essa resposta pronta ao cliente.

**Resolucao iterativa:** o servidor que recebe a consulta apenas devolve a referencia do servidor responsavel pelo proximo nivel da arvore (o subdominio). O cliente precisa entao refazer a consulta nesse outro servidor, repetindo o processo ate chegar a resposta.

Na pratica as duas se combinam: o resolver do cliente faz uma consulta recursiva ao servidor DNS local, e esse servidor percorre a arvore de forma iterativa, a partir da raiz.

**Redundancia de servidores para um mesmo dominio:**

Os servidores sao organizados em uma hierarquia de **primario e secundarios**. Apenas o primario possui a zona editavel; os secundarios obtem uma copia por **transferencia de zona** (AXFR, completa, ou IXFR, incremental).

O controle da sincronizacao vem dos campos do registro **SOA**:

- **Serial**: deve ser incrementado a cada alteracao no arquivo de zona. E por ele que o secundario sabe que ha novidade.
- **Refresh**: de quanto em quanto tempo o secundario compara o Serial com o do primario e, se ele aumentou, puxa a zona.
- **Retry**: intervalo entre novas tentativas, caso a sincronizacao falhe.
- **Expiry**: passado esse tempo sem conseguir sincronizar, o secundario para de responder por aquela zona.
- **Minimum TTL**: tempo de cache negativo, para nomes que nao existem.

A replicacao e de sentido unico, do primario para os secundarios, disparada pelo Refresh ou por uma notificacao NOTIFY enviada pelo primario.

No **atendimento das consultas**, porem, todos sao equivalentes: tanto o primario quanto os secundarios respondem com autoridade pela zona, e o resolver do cliente escolhe qualquer um dos servidores listados nos registros NS do dominio. E justamente isso que garante a disponibilidade do servico.

---

## 2. Por que relogio fisico nao resolve e qual mecanismo usar

Relogios fisicos em nos distintos nunca estarao perfeitamente sincronizados. Existem atrasos assimetricos de rede, desvio (drift) dos cristais de quartzo, que oscilam em frequencias levemente diferentes, e falhas. Protocolos como o NTP reduzem a divergencia para a ordem de 10 ms, mas nao a eliminam.

Ordenar as operacoes por carimbo de tempo real significa, entao, decidir o destino de uma escrita legitima com base em uma diferenca de milissegundos que pode ser apenas erro de sincronizacao, o que leva a perda de dados validos. Em sistemas distribuidos o que importa nao e a hora do mundo real, e sim a **causalidade logica** entre os eventos.

O mecanismo adequado e o **relogio vetorial**. Cada processo mantem um vetor de contadores, em que `Vi[k]` indica quantos eventos ocorridos em Pk ja foram observados por Pi. Diferente do relogio de Lamport, que estabelece apenas uma ordem parcial e nao distingue concorrencia de causalidade, o relogio vetorial permite identificar com exatidao quando dois eventos sao causalmente relacionados e quando sao concorrentes. Com isso a replica reconhece que as duas escritas foram concorrentes e aciona o mecanismo de resolucao de conflitos, em vez de simplesmente deixar a ultima vencer. E a abordagem usada em bancos NoSQL descentralizados como Amazon Dynamo e Riak. A desvantagem e que o tamanho do vetor cresce linearmente com o numero de processos, O(n).

**Comparacao pedida.** V(a) = (2,1,0) e V(b) = (1,2,0):

- a -> b exigiria que toda posicao de V(a) fosse menor ou igual a de V(b). Na primeira posicao, 2 <= 1 e falso.
- b -> a exigiria o inverso. Na segunda posicao, 2 <= 1 e falso.

Como V(a) e maior em uma posicao e menor em outra, nenhum precede o outro: os eventos sao **concorrentes (a || b)**.

---

## 3. Algoritmo do Ditador (Bully)

P3 detecta por timeout que o coordenador P7 nao esta mais respondendo e inicia a eleicao.

1. P3 envia a mensagem **ELEICAO** apenas para os processos com identificador **maior** que o seu, ou seja, para P4, P5, P6 e P7.
2. P4, P5 e P6 estao ativos e respondem **OK**. P7 esta fora e nao responde.
3. Como recebeu pelo menos um OK, **P3 desiste da eleicao**.
4. Cada processo que respondeu OK inicia entao a sua propria eleicao, enviando ELEICAO aos processos maiores que ele. P4 envia para P5, P6 e P7; P5 envia para P6 e P7. Ambos recebem OK de P6 e desistem.
5. P6 envia ELEICAO apenas para P7 e nao recebe resposta alguma. Por isso **P6 se declara o novo coordenador** e envia a mensagem **COORDENADOR** para todos os demais processos.
6. Ao receber COORDENADOR, cada processo define o emissor como o novo lider eleito.

Vence sempre o processo de **maior identificador que esteja ativo**, dai o nome do algoritmo.

**Premissas assumidas:**

- Cada processo possui um identificador unico.
- Todos os processos conhecem os identificadores dos demais.
- Nenhum processo sabe previamente quais processos estao ativos ou inativos.
- Apos o inicio da eleicao, todos os processos concordarao sobre quem sera o novo coordenador.

---

## 4. Falha, erro, defeito e numero de processos

**Falha (fault)** e a causa fisica ou algoritmica do problema. Pode vir de erro de especificacao, de implementacao ou de operacao, de componentes defeituosos, de fadiga de componentes, de interferencias ou de variacoes ambientais.

**Erro (error)** e o estado errôneo em que o sistema entra por causa da falha, e a partir do qual o processamento posterior pode leva-lo a um defeito.

**Defeito (failure)** e o desvio da especificacao, aquilo que se manifesta para fora e que o usuario percebe.

Exemplo do tubo de pitot: a **falha** e o congelamento do tubo; o **erro** e o aviao estar a 400 km/h e o instrumento enviar o valor de 840 km/h; o **defeito** e o piloto nao conseguir aumentar a velocidade. (Nesse exemplo o tipo de falha e **arbitraria**, ou bizantina, porque o sensor continua funcionando e produz saida incorreta sem ser capaz de detectar que esta errada.)

**Numero de processos para tolerar f = 2:**

- **(i) Falhas de parada:** `n >= f + 1 = 3`. Nenhum membro do grupo produz saida incorreta, ele apenas deixa de funcionar. Basta, portanto, que uma replica correta continue viva para fornecer a resposta. O mesmo vale para falhas de omissao e de temporizacao.
- **(ii) Falhas arbitrarias mascaradas por voto:** `n >= 2f + 1 = 5`. Como o processo falho produz saida incorreta sem detectar o erro, o resultado correto so pode ser obtido pelo voto da maioria, o que exige que os processos corretos sejam maioria.
- **(iii) Consenso bizantino:** `n >= 3f + 1 = 7`, ou seja, mais de dois tercos dos participantes precisam ser leais. A exigencia e maior porque o traidor nao produz apenas uma saida errada igual para todos: ele pode enviar mensagens **diferentes para cada participante**, criando desacordo entre os leais. Com apenas 3 generais e 1 traidor nao existe solucao confiavel.

**Por que nao existe detector de falhas confiavel em sistema assincrono:** um detector confiavel precisa afirmar que o processo **falhou**, e nao apenas que ele e suspeito. Em um sistema assincrono nao se pode assumir tempos maximos para processamento ou envio de mensagens, de modo que o silencio de um processo e indistinguivel de lentidao, de falha de omissao ou de falha de parada. Apenas em sistemas sincronos, em que ha tempos de expiracao associados, a deteccao e confiavel. Esse e tambem o motivo pelo qual o resultado FLP (Fischer, 1985) prova ser impossivel obter consenso distribuido em sistemas assincronos, para qualquer modelo de falha.

---

## 5. Seguranca: ransomware e venda de credenciais

**Ransomware nos prontuarios.** A propriedade comprometida e a **disponibilidade**. Os dados continuam existindo e nao foram alterados de forma indevida, mas nao podem ser acessados no momento em que sao necessarios, o que caracteriza disrupcao no acesso ou no uso da informacao. Protecoes adequadas: backups frequentes e isolados, fora do alcance do malware, redundancia de sistemas e um plano de recuperacao previamente testado. Tambem entram aqui a aplicacao tempestiva de correcoes de seguranca, ja que ataques como o WannaCry exploraram vulnerabilidades que ja tinham patch disponivel.

**Venda de credenciais pelo funcionario.** A propriedade comprometida e a **confidencialidade**, por revelacao nao autorizada da informacao. Caso o acesso seja usado para alterar prontuarios, a **integridade** tambem e violada. Protecoes adequadas: controle de acesso com minimo privilegio, autenticacao multifator, segregacao de funcoes, registro de auditoria que permita rastrear acoes ate um individuo (accountability, que junto com integridade e autenticidade sustenta o nao repudio) e revogacao imediata de credenciais no desligamento. Vale observar que as pessoas sao o elo mais fraco da cadeia de seguranca, como no caso do desvio de R$ 541 milhoes da C&M Software, em que um analista forneceu acesso ao sistema em troca de R$ 15 mil.

**Os tres termos aplicados ao caso:**

- **Vulnerabilidade** e a fraqueza em procedimento, configuracao ou implementacao que pode ser explorada. No caso: o sistema sem a atualizacao de seguranca que o ransomware explorou, e a ausencia de duplo fator, de limitacao de privilegios e de monitoramento de acessos que permitiu que uma unica credencial desse acesso amplo aos prontuarios.
- **Ameaca** e qualquer evento, acao, pessoa ou entidade com potencial de causar dano, e existe antes de qualquer coisa acontecer. No caso: a possibilidade de um malware cifrar os dados (ameaca logica) e a possibilidade de um funcionario desonesto vender seu acesso (ameaca interna).
- **Ataque** e a concretizacao de uma ameaca, explorando uma vulnerabilidade para causar dano. No caso: a cifragem efetiva dos prontuarios pelo ransomware e o uso real das credenciais vendidas para acessar o sistema.
