# Acabou a luz: suas câmeras continuam gravando?

_Teste de bancada com o nobreak Intelbras ATTIV 600VA Bivolt_ · 9:00 · 16:9 · voz: vinicius-apresentador

**Status:** rascunho: texto para aprovação; narração não gerada

Gerado por `python ferramentas/longo.py longo-01-acabou-a-luz` a partir do `roteiro.json`: edite o JSON, não este arquivo.

## Regras

- Clipe 'chatgpt-simulacao' sempre com o selo SIMULAÇÃO na tela, e nunca no lugar de um resultado de teste.
- Nenhum tempo de autonomia ou consumo sai da cabeça: valores entre colchetes [ASSIM] só são preenchidos com a medição da bancada.
- Aparelho aberto só nas fotos 15 a 22, feitas desligado da tomada. Nada de abrir equipamento energizado em take.
- Dados técnicos só da etiqueta ou da ficha oficial (ver 'dados_confirmados'). Não citar proteção contra surto/raio: não consta na ficha deste modelo.

## Dados confirmados do produto

- Ficha: Datasheet Intelbras ATTIV 600 BI (cópia do distribuidor Dicomp: dicomp.com.br/downloads/materiais_apoio/datasheet/21603-1.pdf)
- Etiqueta: Foto 02-traseira-tomadas-etiqueta.jpeg (leitura em baixa resolução; regravar em macro no take C07)

| Item | Valor |
|---|---|
| modelo | ATTIV 600 VA BI (etiqueta: ATTIV 600VA BIVOLT) |
| topologia | Interativo |
| potencia | 600 VA / 300 W (fator de potência 0,5) |
| entrada | 120 V~ / 220 V~, bivolt automático; variação 96-144 V~ / 176-264 V~; 60 Hz |
| saida | 120 V~; regulação modo rede ±10%, modo bateria ±5% |
| transferencia | < 8 ms |
| onda_bateria | Semissenoidal (retangular) |
| tomadas | 4 tomadas de 10 A (NBR 14136) |
| bateria | 1 × 12 V 7 Ah, selada chumbo-ácido (VRLA); sem conector para bateria externa |
| recarga | até 10 h |
| protecoes | sub/sobretensão (passa ao modo bateria); descarga da bateria (até 10,2 V); sobrecarga (rede: fusível rearmável; bateria: limitador de corrente) |
| outros | religamento automático; disjuntor 5 A; cabo de 1 m |
| dimensoes_peso | 124 × 214 × 269 mm; 6,142 kg |
| aplicacao_na_ficha | lista 'Sistema de segurança CFTV' e 'Roteador e Switch' entre os usos |
| avisos_da_ficha | não usar com fontes PFC, equipamentos a motor, impressoras laser e de sustentação à vida |
| autonomia | NÃO CONSTA na ficha: só vale o que medirmos |

## Clipes

| Clipe | Início | Duração | Categoria | Título | Narração estimada |
|---|---|---|---|---|---|
| C01 | 0:00 | 10 s | take-bancada | Gancho: o corte de energia | ~3 s |
| C02 | 0:10 | 7 s | chatgpt-simulacao | Apagão sem nobreak | ~7 s |
| C03 | 0:17 | 18 s | fotos-reais | Promessa do vídeo | ~14 s |
| C04 | 0:35 | 20 s | chatgpt-simulacao | Câmera funcionando e o apagão em casa | ~12 s |
| C05 | 0:55 | 30 s | grafico | Diagrama do sistema | ~21 s |
| C06 | 1:25 | 45 s | fotos-reais | Closes e ficha do ATTIV 600VA | ~26 s |
| C07 | 2:10 | 15 s | take-bancada | Etiqueta em macro e liga/desliga | ~7 s |
| C08 | 2:25 | 30 s | grafico | VA x W e o que não ligar | ~19 s |
| C09 | 2:55 | 60 s | fotos-reais | Vista explodida fiel | ~27 s |
| C10 | 3:55 | 35 s | grafico | Modo rede x modo bateria e proteções | ~20 s |
| C11 | 4:30 | 60 s | take-bancada | Medindo a carga | ~17 s |
| C12 | 5:30 | 115 s | take-bancada | O teste: corte, timelapse e desligamento | ~17 s |
| C13 | 7:25 | 55 s | take-bancada | Resultado e conferência da gravação | ~18 s |
| C14 | 8:20 | 25 s | grafico | O que levar daqui | ~14 s |
| C15 | 8:45 | 15 s | fotos-reais | Fechamento | ~10 s |

Narração: 3715 caracteres (~3.9 min de voz; créditos ElevenLabs estimados: 4300 com margem de regravação).

## Abertura

### C01 · Gancho: o corte de energia (0:00, 10 s, take-bancada)

**Enquadramento:** Plano geral frontal da bancada, lente na altura do tampo (35 mm equiv.), câmera fixa em tripé. Nobreak à esquerda, monitor com as 4 imagens ao fundo, cronômetro grande visível.

- 3 s: Plano geral: bancada rodando, cronômetro em 00:00, monitor com 4 imagens ao vivo.
- 2 s: Detalhe: mão puxa o plugue do filtro de linha da tomada da parede (nunca abrir equipamento).
- 3 s: Volta ao plano geral: luz da bancada apaga, monitor segue com as 4 imagens; som direto do apito do nobreak.
- 2 s: Close do cronômetro começando a contar.

> [tenso, baixo] Vou cortar a energia agora. Olha o monitor.

### C02 · Apagão sem nobreak (0:10, 7 s, chatgpt-simulacao)

**Enquadramento:** Clipe do ChatGPT: mesa com monitor mostrando 4 câmeras, gravador ao lado; a energia cai e o monitor apaga. Câmera parada. Selo SIMULAÇÃO.

- 3 s: Monitor com as 4 câmeras ao vivo, gravador na mesa.
- 3 s: A energia cai: o monitor apaga.
- 1 s: Último quadro segurado (monitor apagado) enquanto termina a fala.

> [sério, conversando] Quando a luz cai, a maioria dos sistemas de câmera apaga junto. E é bem nessa hora que alguém pode aproveitar.

### C03 · Promessa do vídeo (0:17, 18 s, fotos-reais)

**Enquadramento:** Fotos verticais centralizadas sobre fundo desfocado da própria foto; zoom lento de 100% a 108%; título grande à esquerda.

- 6 s: Foto 06 (frente), zoom lento; título do vídeo entra à esquerda.
- 6 s: Foto 05 (diagonal), pan suave para a direita.
- 6 s: Foto 07 (outra diagonal); selo 'TESTE REAL NA BANCADA'.

**Fotos:** `06-frente.jpeg`, `05-frente-diagonal.jpeg`, `07-frente-diagonal-2.jpeg`

> [animado, direto] Hoje a gente testa de verdade: um nobreak Intelbras Átiv seiscentos vê-á Bivolt, ligado num sistema de câmeras aqui na bancada. A gente cortou a energia e marcou o tempo. O resultado tá no final, e não é chute: é medido.

## O que apaga quando falta luz

### C04 · Câmera funcionando e o apagão em casa (0:35, 20 s, chatgpt-simulacao)

**Enquadramento:** Plano médio de sala com estante; gravador e roteador na estante, monitor ligado com 4 imagens. Depois o apagão: monitor, gravador e roteador apagam.

- 8 s: Sala à noite, monitor com 4 câmeras, LEDs do gravador e do roteador piscando.
- 4 s: Luz da sala apaga; monitor apaga.
- 8 s: Close do gravador e do roteador apagados no escuro.

**Prompt sugerido (ChatGPT):** Vídeo 16:9 realista, sala de casa brasileira à noite, estante com gravador de câmeras (DVR) e roteador com LEDs acesos, monitor mostrando 4 imagens de câmeras; queda de energia apaga a sala, o monitor e os LEDs; câmera parada, sem pessoas, sem texto, sem marcas.

> [explicando] E não apaga só a câmera. Sem energia, para o gravador, que é quem guarda as imagens. Para a fonte ou o switch que alimenta as câmeras. E para o roteador, que leva a imagem até o seu celular.

### C05 · Diagrama do sistema (0:55, 30 s, grafico)

**Enquadramento:** Diagrama horizontal: CÂMERAS → FONTE/SWITCH → GRAVADOR → ROTEADOR → CELULAR. Cada bloco ganha um raio 'precisa de energia'; no fim, uma moldura 'NOBREAK' envolve gravador, fonte e roteador.

- 10 s: Blocos entram da esquerda para a direita.
- 10 s: Ícone de energia acende em cada bloco.
- 10 s: Moldura do nobreak abraça os blocos que precisam ficar ligados.

> [didático] Então pensa no sistema como uma corrente. A câmera precisa de energia, que vem da fonte ou do switch. A imagem vai pro gravador, que grava no HD. E pra você ver no celular, o roteador e a internet também precisam estar ligados. Se um desses elos apaga, o sistema para. O nobreak entra pra segurar essa corrente funcionando quando a luz cai.

## Conhecendo o ATTIV 600VA

### C06 · Closes e ficha do ATTIV 600VA (1:25, 45 s, fotos-reais)

**Enquadramento:** Closes das fotos com zoom no detalhe citado; cartões com os dados da ficha à esquerda, com a fonte 'Ficha técnica Intelbras'.

**Fotos:** `04-traseira-topo-etiqueta.jpeg`, `02-traseira-tomadas-etiqueta.jpeg`, `01-traseira-tomadas.jpeg`, `08-lateral-1.jpeg`

> [conversando] Esse é o Átiv seiscentos vê-á Bivolt, da Intelbras. Pela ficha técnica, ele é um nobreak interativo de seiscentos vê-á, ou trezentos watts. A entrada é bivolt automático, mas a saída é sempre cento e vinte volts. Atrás ficam as quatro tomadas de saída, no padrão novo. E dentro tem uma bateria de doze volts e sete ampère-hora. A própria ficha lista sistema de CFTV, roteador e switch entre os usos indicados.

### C07 · Etiqueta em macro e liga/desliga (2:10, 15 s, take-bancada)

**Enquadramento:** Macro da etiqueta traseira (legível, luz lateral suave, sem reflexo). Depois detalhe frontal: aperta o botão, LED acende; gravar o som do alarme.

> [conversando] E tudo isso tá confirmado na etiqueta do próprio aparelho: seiscentos vê-á, trezentos watts, saída cento e vinte volts.

### C08 · VA x W e o que não ligar (2:25, 30 s, grafico)

**Enquadramento:** Conta animada: 600 VA × 0,5 = 300 W. Barra de 0 a 300 W (a carga do nosso sistema entra depois, no C11). Lista dos avisos da ficha com ícones riscados.

> [didático] Aqui tem uma pegadinha. Seiscentos vê-á não são seiscentos watts. Com fator de potência zero vírgula cinco, ele entrega até trezentos watts. Então a regra é: some o consumo em watts de tudo que vai ligado, e fique abaixo disso. E a ficha avisa: nada de motor, impressora laser ou fonte com PFC ligados nele.

## Por dentro

### C09 · Vista explodida fiel (2:55, 60 s, fotos-reais)

**Enquadramento:** Foto 16 em tela cheia escurecida; as peças recortadas da própria foto se afastam com rótulos (vista explodida 2,5D fiel à foto). Depois closes das fotos 20, 21 e 19. Aviso fixo: 'Aberto desligado da tomada, só para foto'.

**Fotos:** `16-aberto-de-cima.jpeg`, `15-aberto-geral.jpeg`, `20-aberto-bateria-conectores.jpeg`, `21-aberto-transformador.jpeg`, `19-aberto-placa-close.jpeg`

> [sério] Pra mostrar por dentro, a gente abriu esse aparelho desligado e fora da tomada, só pra foto. Não abra o seu: tem risco e perde a garantia. [explicando] Em cima fica a bateria, selada, de doze volts. Do lado, o transformador. Na lateral, a placa de controle, que decide a hora de passar pra bateria. E embaixo, as ligações das tomadas de saída. Enquanto tem luz, ele carrega a bateria e regula a tensão. Quando a luz cai, é essa placa que faz a troca.

### C10 · Modo rede x modo bateria e proteções (3:55, 35 s, grafico)

**Enquadramento:** Duas colunas: MODO REDE (carrega a bateria, regula ±10%) e MODO BATERIA (troca em menos de 8 ms, onda semissenoidal, ±5%). Embaixo, as proteções da ficha. Nada sobre surto ou raio.

> [didático] Pela ficha, essa troca leva menos de oito milissegundos: rápido o bastante pra câmera e o gravador nem perceberem. E ele tem proteção contra subtensão e sobretensão, contra descarga total da bateria e contra sobrecarga. Quando a luz volta, ele religa sozinho e começa a recarregar, o que pode levar até dez horas.

## A carga do nosso sistema

### C11 · Medindo a carga (4:30, 60 s, take-bancada)

**Enquadramento:** Plano médio da bancada + detalhe do visor do medidor de energia de tomada. Medir isolado: gravador, fonte/switch com as 4 câmeras, roteador; depois tudo junto no nobreak. Câmeras com infravermelho ligado (cenário escuro), que é quando consomem mais.

> [conversando] Agora a nossa carga. Com um medidor de tomada, a gente mediu cada aparelho. O gravador: [CARGA_GRAVADOR_W] watts. As quatro câmeras com a fonte: [CARGA_CAMERAS_W] watts. O roteador: [CARGA_ROTEADOR_W] watts. Tudo junto: [CARGA_W] watts, abaixo dos trezentos que ele aguenta.

## O teste

### C12 · O teste: corte, timelapse e desligamento (5:30, 115 s, take-bancada)

**Enquadramento:** Câmera A: plano geral fixo durante todo o teste (vira timelapse). Câmera B: close do painel do nobreak e do cronômetro. Captura HDMI da tela do gravador. Corte em 2 ângulos; desligamento com o som.

> [sério] Antes do teste, o nobreak ficou [HORAS_CARGA] horas carregando, como pede o manual. Câmeras gravando, cronômetro zerado. Energia cortada.
>
> [narrando] Daqui pra frente o relógio corre e a gente só observa. As imagens continuam ao vivo e o gravador continua gravando.
>
> [tenso] E é aqui que ele desliga.

## Resultado

### C13 · Resultado e conferência da gravação (7:25, 55 s, take-bancada)

**Enquadramento:** Captura HDMI: reprodução no gravador, linha do tempo do período do teste. Cartão de resultado com as condições. Depois a energia volta e o nobreak religa.

> [firme] Resultado: com [CARGA_W] watts ligados, o sistema ficou no ar por [TEMPO_TESTE_1]. Repetimos o teste e deu [TEMPO_TESTE_2]. E o mais importante: na reprodução do gravador, a gravação não tem buraco durante a falta de luz. Lembra: esse tempo vale pra essa carga. Mais câmeras, menos tempo.

### C14 · O que levar daqui (8:20, 25 s, grafico)

**Enquadramento:** Lista de 3 itens com ícones.

> [conversando] Então, três dicas. Um: ligue no nobreak o gravador, as câmeras e o roteador, senão você não vê nada no celular. Dois: some os watts e fique abaixo do limite. Três: o tempo depende da sua carga, então teste o seu sistema.

### C15 · Fechamento (8:45, 15 s, fotos-reais)

**Enquadramento:** Foto 05 com zoom lento; cartão 'comenta' e depois cartão final com cftvclube.com.br; chamada para o próximo episódio (teste à noite).

**Fotos:** `05-frente-diagonal.jpeg`

> [animado] E aí, na sua casa as câmeras aguentam quanto tempo sem luz? Comenta aqui embaixo. No próximo vídeo, teste de câmera à noite. Mais dicas em cftvclube ponto com ponto br.
