# Acabou a luz: suas câmeras continuam gravando?

_Nobreak Intelbras ATTIV 600 VA BI: por fora, por dentro e quanto tempo segura_ · v7 · 8:47 · 16:9 · voz: vinicius-apresentador

**Status:** v3 final para postagem: narração com a voz clonada do Vinícius; C04 adaptado do take de apagão (simulação); C13 guia visual sem leitura

Gerado por `python ferramentas/longo.py longo-01-acabou-a-luz --texto` a partir do `roteiro.json`: edite o JSON, não este arquivo.

## Linguagem visual

Referência: Carrossel 'Vai viajar?' (CriaFactory GPT/Em revisão/Vai viajar - CFTV Clube)

- Foto grande em tela, luz cinematográfica, produto real em destaque.
- Verde da marca #00D884 sobre fundo verde-petróleo escuro; logo CFTV Clube no canto.
- Texto curto sobre a cena: sobretítulo verde, título branco + verde, uma linha de apoio.
- Sem divisórias, sem cards de apresentação, sem imagens miúdas.
- Cenas explicativas em animação 2D própria (ferramentas/longo_anim.py): diagramas em traço branco e verde sobre o fundo verde-petróleo, sincronizados com a fala. Fotos reais e o take do ChatGPT entram como complemento.
- v5 (05/12): padrão 2D dos Shorts (ferramentas/longo2d.py): cenário 2D, Vinícius em 2D apresentando, ATTIV recortado sem o fundo da loja; fotos por dentro numa moldura FOTO REAL; sem o take do ChatGPT.
- v6 (05/12): fotos do ATTIV sem fundo enviadas pelo Vinícius (recortes/v2); closes internos em moldura FOTO REAL.
- v7 (05/12): imagens reais de câmera durante chuva forte com a energia caída e o sistema no nobreak (vídeos enviados pelo Vinícius), depois do modo bateria.

## Regras

- Clipe do ChatGPT sempre com selo na tela: SIMULAÇÃO (cena encenada) ou ILUSTRAÇÃO (baseada nas fotos reais).
- Números de autonomia só como ESTIMATIVA da calculadora Intelbras. Nada de selo 'teste real' sem tomada medida.
- Aparelho aberto só nas fotos 15 a 22, feitas desligado da tomada. Nada de abrir equipamento energizado em take.
- Não inventar peças nem detalhes do modelo: só o que está nas fotos, na etiqueta ou na ficha oficial. Não citar proteção contra surto/raio (não consta na ficha).

## Dados confirmados do produto

- Ficha: Datasheet Intelbras ATTIV 600 BI (cópia do distribuidor Dicomp: dicomp.com.br/downloads/materiais_apoio/datasheet/21603-1.pdf)
- Etiqueta: Foto 02-traseira-tomadas-etiqueta.jpeg (baixa resolução; regravar em macro no take de bancada)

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
| ambiente | 0-40 °C; umidade 0-90% sem condensação |
| dimensoes_peso | 124 × 214 × 269 mm; 6,142 kg |
| aplicacao_na_ficha | lista 'Sistema de segurança CFTV' e 'Roteador e Switch' entre os usos |
| avisos_da_ficha | não usar com fontes PFC, equipamentos a motor, impressoras laser e de sustentação à vida |
| autonomia | não consta na ficha |

## Estimativas usadas na narrativa

| Uso | Câmeras | Consumo | Autonomia | Rótulo na tela |
|---|---|---|---|---|
| padrao | 8 | 55 W | ≈ 22 min | Estimativa padrão da calculadora Intelbras |
| comparacao | 6 | 52 W | ≈ 23 min | Comparação ilustrativa, não é medição |

## Clipes

| Clipe | Início | Duração | Categoria | Título | Status | Narração estimada |
|---|---|---|---|---|---|---|
| C01 | 0:00 | 10.467 s | animacao | Apagão sem nobreak | pronto (animação 2D própria; substitui o take do ChatGPT na abertura) | ~6 s |
| C02 | 0:10 | 21.467 s | fotos-reais | Produto em destaque: a pergunta | pronto | ~19 s |
| C03 | 0:31 | 20.0 s | fotos-reais | A estimativa da calculadora | pronto | ~19 s |
| C04 | 0:51 | 24.167 s | animacao | Casa à noite: gravador e roteador apagam | animação 2D própria (v5: sem o take do ChatGPT) | ~18 s |
| C05 | 1:16 | 30.467 s | animacao | A corrente do sistema |  | ~26 s |
| C06 | 1:46 | 40.667 s | fotos-reais | Por fora: frente e diagonais | pronto | ~38 s |
| C07 | 2:27 | 37.533 s | fotos-reais | Por trás: tomadas, cabo e etiqueta | pronto | ~34 s |
| C08 | 3:04 | 37.667 s | animacao | VA não é watt |  | ~31 s |
| C09 | 3:42 | 17.567 s | fotos-reais | Por dentro: corte limpo do fechado para o aberto | montado com fotos reais (corte seco do fechado para o aberto; sem abertura simulada) | ~11 s |
| C10 | 4:00 | 29.433 s | fotos-reais | Aberto: as peças reais | pronto | ~24 s |
| C11 | 4:29 | 31.8 s | animacao | Modo rede, modo bateria e a volta da luz |  | ~28 s |
| C11R1 | 5:01 | 15.8 s | video-real | Na prática: chuva forte (câmera 1) | pronto (vídeo real do Vinícius) | ~12 s |
| C11R2 | 5:17 | 15.6 s | video-real | Na prática: chuva forte (câmera 3) | pronto (vídeo real do Vinícius) | ~11 s |
| C11B | 5:32 | 27.733 s | fotos-reais | As proteções que constam na ficha | pronto | ~26 s |
| C12 | 6:00 | 40.2 s | animacao | A conta: estimativa e comparação ilustrativa |  | ~34 s |
| C12B | 6:40 | 32.9 s | fotos-reais | E se precisar de mais tempo? | pronto | ~29 s |
| C13 | 7:13 | 39.733 s | animacao | Como descobrir o consumo do seu sistema | guia visual (sem filmagem, sem leitura e sem resultado de teste) | ~34 s |
| C14 | 7:53 | 28.7 s | fotos-reais | Onde instalar | pronto | ~25 s |
| C15 | 8:21 | 25.167 s | fotos-reais | Resumo e chamada | pronto | ~18 s |

Narração: 7049 caracteres (~7.3 min de voz; créditos ElevenLabs estimados: 8100 com margem de regravação).

## Abertura

### C01 · Apagão sem nobreak (0:00, 10.467 s, animacao)

**Enquadramento:** Animação 2D: monitor com 4 câmeras e REC; na queda de energia a tela pisca e apaga, o gravador para e o relógio do REC congela.

- 10.467 s: Monitor desenhado com as 4 câmeras; a luz cai e tudo apaga.

- Tela 0.65–10.47 s: FALTOU LUZ · Tudo / apagou.

> [sério, baixo] Faltou luz. O monitor apaga, o gravador para... e, daquele momento em diante, nada fica gravado.

### C02 · Produto em destaque: a pergunta (0:10, 21.467 s, fotos-reais)

**Enquadramento:** Foto 06 (frente) grande à direita, luz de recorte, push-in lento; texto à esquerda sobre o escuro da cena.

- 21.467 s: Frente do ATTIV, centro no painel frontal, aproximando devagar. · foto `06-frente.jpeg`, zoom 1.55→1.72

- Tela 0.86–21.47 s: NOBREAK INTELBRAS ATTIV 600 VA BI · Acabou a luz? / Suas câmeras continuam gravando?

> [firme] Acabou a luz: suas câmeras continuam gravando? Na maioria das casas e empresas, a resposta é não. E é justamente nessa hora, com tudo escuro, que muita coisa acontece. [conversando] Hoje eu vou te mostrar um nobreak por fora, por dentro e, principalmente, quanto tempo ele consegue segurar o seu sistema funcionando.

### C03 · A estimativa da calculadora (0:31, 20.0 s, fotos-reais)

**Enquadramento:** Foto 05 (diagonal) grande à direita, pan lateral lento; número grande em verde à esquerda com o rótulo ESTIMATIVA.

- 20.0 s: Diagonal do ATTIV, deslizando da direita para o centro-direita. · foto `05-frente-diagonal.jpeg`, zoom 1.5→1.6

- Tela 0.83–20.0 s: ESTIMATIVA · CALCULADORA INTELBRAS · ~22 min · 8 câmeras · 55 W (selo ESTIMATIVA)

> [conversando] Pra você ter uma ideia: pela calculadora da Intelbras, um sistema com oito câmeras, consumindo cinquenta e cinco watts, fica cerca de vinte e dois minutos no ar com esse aqui. É uma estimativa, não uma medição. E até o final do vídeo você vai entender de onde vem esse número, e como calcular o seu.

## O que apaga quando falta luz

### C04 · Casa à noite: gravador e roteador apagam (0:51, 24.167 s, animacao)

**Enquadramento:** Abre no take de apagão (monitor e gravador; o LED do gravador apaga com a fala). Corte seco para a animação: câmera, gravador, fonte/switch e roteador apagam um a um, e o resultado: sem gravação e sem acesso remoto.

- 6.23 s: Monitor com as 4 câmeras e o gravador ligados (take mais lento).
- 17.937 s: Close no gravador: o LED apaga quando a energia cai; último quadro segurado.

- Tela 0.4–24.17 s: O QUE APAGA · Não é só / a câmera.

> [explicando] Mas primeiro: o que exatamente apaga quando falta luz? Não é só a câmera. Para o gravador, que guarda as imagens. Para a fonte ou o switch, que alimenta as câmeras. E para o roteador, que leva a imagem até o seu celular. Resultado: você fica sem gravação e sem acesso remoto, ao mesmo tempo.

### C05 · A corrente do sistema (1:16, 30.467 s, animacao)

**Enquadramento:** Animação 2D: o sistema desenhado como corrente (câmera, fonte, gravador, roteador, internet, celular). Um elo quebra e tudo apaga; o nobreak entra por baixo e religa; sem energia no roteador, o celular fica sem imagem e o gravador segue gravando.

- 30.467 s: Corrente animada.

- Tela 0.4–10.95 s: PENSA NUMA CORRENTE · Cada elo / depende do outro.
- Tela 10.9–14.01 s: UM ELO APAGA · A corrente / inteira para.
- Tela 13.96–19.16 s: O PAPEL DO NOBREAK · Segurar / a corrente.
- Tela 19.11–30.47 s: E O ROTEADOR? · Sem ele, / nada no celular.

> [didático] Pensa no sistema como uma corrente. A câmera depende da fonte. A imagem depende do gravador. E pra você ver de longe, depende do roteador e da internet. Se um elo apaga, a corrente inteira para. O papel do nobreak é segurar essa corrente funcionando enquanto a luz não volta. E tem um detalhe que pouca gente lembra: se o roteador também ficar sem energia, você não vê nada pelo celular, mesmo com o gravador ligado.

## Conhecendo o ATTIV 600 VA

### C06 · Por fora: frente e diagonais (1:46, 40.667 s, fotos-reais)

**Enquadramento:** Três planos grandes: frente, diagonal da outra lateral e macro do logo frontal. Luz de recorte.

- 11.47 s: Frente, pan da esquerda para a direita. · foto `06-frente.jpeg`, zoom 1.6→1.7
- 8.36 s: Diagonal pela outra lateral. · foto `07-frente-diagonal-2.jpeg`, zoom 1.5→1.62
- 20.837 s: Macro do logo intelbras no painel frontal. · foto `07-frente-diagonal-2.jpeg`, zoom 2.6→2.9

- Tela 0.4–19.83 s: INTELBRAS ATTIV 600 VA BI · Nobreak / interativo · 124 × 214 × 269 mm
- Tela 19.88–26.96 s: ENTRADA · Bivolt / automático · 120 V ou 220 V: ele se ajusta sozinho
- Tela 27.01–40.67 s: INTERATIVO · Corrige a tensão / da rede · Saída: ±10% no modo rede

> [conversando] Esse é o Átiv seiscentos vê-á Bivolt, da Intelbras. Um nobreak interativo e compacto, com pouco mais de seis quilos, que cabe numa prateleira ao lado do gravador. Ele foi pensado pra eletrônicos como câmeras, gravador, roteador e switch: a própria ficha técnica lista sistema de CFTV entre os usos. A entrada é bivolt automático: pode ligar em cento e vinte ou em duzentos e vinte volts, que ele se ajusta sozinho. [explicando] E interativo quer dizer o seguinte: com energia na rede, ele também corrige a tensão quando ela sobe ou desce um pouco, e mantém a saída dentro de uma faixa de mais ou menos dez por cento.

### C07 · Por trás: tomadas, cabo e etiqueta (2:27, 37.533 s, fotos-reais)

**Enquadramento:** Traseira grande, depois macros das tomadas e da etiqueta, e a base com o cabo.

- 6.25 s: Traseira inteira. · foto `02-traseira-tomadas-etiqueta.jpeg`, zoom 1.55→1.65
- 19.23 s: Macro das 4 tomadas, tilt descendo. · foto `02-traseira-tomadas-etiqueta.jpeg`, zoom 2.4→2.65
- 5.8 s: Macro da etiqueta (leitura fiel só no take de bancada). · foto `02-traseira-tomadas-etiqueta.jpeg`, zoom 2.6→2.75
- 6.253 s: Macro da base traseira com o cabo de força. · foto `01-traseira-tomadas.jpeg`, zoom 2.2→2.4

- Tela 0.4–25.48 s: SAÍDA · 4 tomadas / de 10 A · Saída sempre em 120 V
- Tela 25.53–37.53 s: NA ETIQUETA · 600 VA / 300 W · Cabo de força de 1 m

> [explicando] Atrás ficam as quatro tomadas de saída, de dez ampères, no padrão brasileiro de três pinos. Quatro tomadas dão conta do básico: gravador, fonte ou switch das câmeras e roteador, e ainda sobra uma. Mesmo com entrada bivolt, a saída é sempre cento e vinte volts: confira se o gravador, a fonte e o roteador aceitam essa tensão. Muita fonte é bivolt, mas vale olhar a etiqueta de cada uma. Na etiqueta do nobreak estão os números que importam: seiscentos vê-á e trezentos watts. E o cabo de força tem um metro, então planeje uma tomada perto.

### C08 · VA não é watt (3:04, 37.667 s, animacao)

**Enquadramento:** Animação 2D: a conta 600 VA × 0,5 = 300 W e a barra até o limite com folga; onda senoidal (tomada) × semissenoidal (bateria); usos previstos com ✓; motor, impressora laser e fonte PFC com ✕.

- 37.667 s: Conta, ondas e usos animados.

- Tela 0.4–18.18 s: A PEGADINHA · VA não é / watt.
- Tela 18.13–25.02 s: NO MODO BATERIA · NA FICHA · Onda / semissenoidal
- Tela 24.97–29.64 s: USOS PREVISTOS NA FICHA · Pode / ligar
- Tela 29.59–37.67 s: A FICHA AVISA · Não ligue / nele

> [didático] Aqui tem uma pegadinha. Seiscentos vê-á não são seiscentos watts. Com fator de potência zero vírgula cinco, ele entrega no máximo trezentos watts. Então a regra é: some o consumo em watts de tudo que vai ligado nele e fique bem abaixo disso. Outro detalhe da ficha: no modo bateria, a forma de onda é semissenoidal, diferente da tomada. Câmera, gravador, roteador e switch estão entre os usos previstos. Mas a própria ficha avisa: nada de motor, impressora laser ou fonte com PFC ligados nele.

## Por dentro

### C09 · Por dentro: corte limpo do fechado para o aberto (3:42, 17.567 s, fotos-reais)

**Enquadramento:** Sem animação de abertura: não há foto do lado da tampa fechado na mesma perspectiva da foto aberta 15 (as laterais 08 a 13 mostram o lado oposto, com o cabo à esquerda). Então: lado da tampa fechado (foto 05), corte seco para o aparelho aberto (foto 15) e close real da placa e da bateria (foto 18).

- 3.42 s: Fechado: frente e o lado da tampa, push-in leve. · foto `05-frente-diagonal.jpeg`, zoom 1.5→1.58
- 7.56 s: Corte seco: o mesmo lado, aberto (foto real, desligado da tomada). · foto `15-aberto-geral.jpeg`, zoom 1.3→1.38
- 6.587 s: Close real: placa de controle e bateria, tilt subindo. · foto `18-aberto-placa-e-bateria.jpeg`, zoom 1.6→1.72

- Tela 0.4–3.37 s: POR DENTRO · O que tem / aí dentro?
- Tela 3.67–17.57 s: FOTO REAL · ABERTO DESLIGADO DA TOMADA · Bateria, transformador, / placa e tomadas

> [explicando] Agora, por dentro. São quatro partes principais: a bateria, o transformador, a placa de controle e as ligações das tomadas. Vamos ver cada uma de perto, nas fotos reais.

### C10 · Aberto: as peças reais (4:00, 29.433 s, fotos-reais)

**Enquadramento:** Fotos reais do aparelho aberto, uma peça por plano, com o nome da peça em texto sobre a cena.

- 9.86 s: Aberto, visto de cima: o conjunto. · foto `16-aberto-de-cima.jpeg`, zoom 1.25→1.35
- 5.26 s: Macro da bateria. · foto `16-aberto-de-cima.jpeg`, zoom 2.3→2.45
- 2.14 s: Macro do transformador. · foto `16-aberto-de-cima.jpeg`, zoom 2.3→2.45
- 6.69 s: Placa de controle, tilt subindo. · foto `16-aberto-de-cima.jpeg`, zoom 2.0→2.15
- 5.483 s: Ligações das tomadas de saída e entrada do cabo. · foto `16-aberto-de-cima.jpeg`, zoom 2.3→2.45

- Tela 0.4–9.86 s: FOTO REAL · Aberto desligado / da tomada. · Não abra o seu: tem risco e perde a garantia
- Tela 9.91–15.12 s: BATERIA · 12 V · 7 Ah · Selada, chumbo-ácido (VRLA)
- Tela 15.17–17.26 s: TRANSFORMADOR · O bloco / do meio
- Tela 17.31–23.95 s: PLACA DE CONTROLE · Percebe a queda / e troca
- Tela 24.0–29.43 s: TOMADAS DE SAÍDA · As ligações / da traseira

> [sério] Essas são as fotos reais: abrimos o aparelho desligado e fora da tomada, só pra mostrar. Não abra o seu: tem risco e perde a garantia. [explicando] Essa é a bateria: selada, de chumbo-ácido, doze volts e sete ampère-hora. Esse bloco é o transformador. Essa placa verde é o controle: é ela que percebe a queda de energia e passa tudo pra bateria. E aqui chegam as ligações das tomadas de saída.

### C11 · Modo rede, modo bateria e a volta da luz (4:29, 31.8 s, animacao)

**Enquadramento:** Animação 2D: rede elétrica → nobreak → sistema, com a bateria embaixo. Modo rede (carrega), a luz cai (modo bateria em < 8 ms), a luz volta (religa e recarrega, até 10 h).

- 31.8 s: Fluxo de energia animado.

- Tela 0.4–6.72 s: MODO REDE · Carrega / e regula
- Tela 6.67–18.15 s: A LUZ CAIU · Modo / bateria
- Tela 18.1–31.8 s: A LUZ VOLTOU · Religa sozinho / e recarrega

> [didático] Enquanto tem energia, ele trabalha no modo rede: carrega a bateria e segura a tensão na faixa certa. Se a luz cai, ou se a tensão sobe ou desce demais, ele passa pro modo bateria em menos de oito milissegundos: rápido o bastante pra câmera e o gravador seguirem ligados. Quando a energia volta, ele religa sozinho e começa a recarregar. Só que a recarga completa pode levar até dez horas: se a luz cair de novo logo depois, o tempo vai ser menor.

## Na prática: a chuva

### C11R1 · Na prática: chuva forte (câmera 1) (5:01, 15.8 s, video-real)

**Enquadramento:** Gravação real da câmera 1 durante a chuva forte, numa moldura grande; a energia da rua já tinha caído e o sistema seguia no nobreak.


- Tela 0.6–15.8 s: IMAGEM REAL · CHUVA FORTE · Sem energia na rua, / gravando no nobreak

> [sério] E isso não é só teoria. Essas são imagens reais, gravadas durante uma chuva forte. A energia da rua já tinha caído... mas o sistema estava ligado no nobreak, e as câmeras continuaram gravando.

### C11R2 · Na prática: chuva forte (câmera 3) (5:17, 15.6 s, video-real)

**Enquadramento:** Gravação real da câmera 3 na mesma chuva: vento, chuva e sujeira voando, e a gravação seguindo.


- Tela 0.6–15.6 s: A GRAVAÇÃO SEGUIU · Quando falta luz, / o sistema fica de pé

> [explicando] Olha essa outra câmera: vento, chuva, sujeira voando... e a gravação seguiu. É exatamente pra esse momento que o nobreak existe: quando falta luz, o sistema continua de pé.

## Proteções

### C11B · As proteções que constam na ficha (5:32, 27.733 s, fotos-reais)

**Enquadramento:** Fotos reais do aparelho aberto (bateria e conectores, transformador), escurecidas sob o texto.

- 10.39 s: Bateria e conectores, push-in. · foto `20-aberto-bateria-conectores.jpeg`, zoom 1.35→1.48
- 17.343 s: Transformador, deslizando. · foto `21-aberto-transformador.jpeg`, zoom 1.35→1.48

- Tela 0.4–10.39 s: PROTEÇÃO · NA FICHA · Sub e / sobretensão · Passa para o modo bateria
- Tela 10.44–17.07 s: PROTEÇÃO · NA FICHA · Descarga / da bateria · Desliga perto de 10,2 V
- Tela 17.12–27.73 s: PROTEÇÃO · NA FICHA · Sobrecarga · Rede: fusível rearmável · Bateria: limitador de corrente

> [explicando] E ele também se protege, e protege o que está ligado nele. Se a tensão da rede sobe ou desce além da faixa, ele passa pro modo bateria, em vez de repassar o problema. Quando a bateria vai se esgotando, ele desliga perto de dez vírgula dois volts, pra não acabar com a bateria. E se você ligar coisa demais, tem proteção contra sobrecarga: na rede, com um fusível rearmável, e na bateria, com um limitador de corrente.

## Quanto tempo ele segura

### C12 · A conta: estimativa e comparação ilustrativa (6:00, 40.2 s, animacao)

**Enquadramento:** Animação 2D: consumo → tempo; barras das estimativas da calculadora (8 câmeras · 55 W ≈ 22 min, ESTIMATIVA; 6 câmeras · 52 W ≈ 23 min, ILUSTRATIVO); o consumo do conjunto.

- 40.2 s: Gráfico de barras animado.

- Tela 0.4–5.77 s: QUANTO TEMPO SEGURA? · Depende do / consumo
- Tela 5.72–15.5 s: CALCULADORA INTELBRAS · Estimativa, / não medição (selo ESTIMATIVA)
- Tela 15.45–27.95 s: COMPARAÇÃO ILUSTRATIVA · Não é / medição (selo ILUSTRATIVO)
- Tela 27.9–40.2 s: O QUE MANDA · O consumo / do conjunto

> [conversando] E quanto tempo ele segura? Depende do consumo total, em watts. Na calculadora da Intelbras, a estimativa padrão para um sistema com oito câmeras consumindo cinquenta e cinco watts é de cerca de vinte e dois minutos. Agora uma comparação ilustrativa: com seis câmeras e cinquenta e dois watts, a estimativa sobe só pra uns vinte e três minutos. Repara: tirar duas câmeras quase não mudou o tempo. O que manda é o consumo do conjunto todo: gravador, fonte, switch e roteador. Por isso, antes de confiar num número, descubra o consumo do seu sistema.

### C12B · E se precisar de mais tempo? (6:40, 32.9 s, fotos-reais)

**Enquadramento:** Traseira em diagonal e topo com a etiqueta, grandes, sob o texto.

- 18.67 s: Traseira em diagonal. · foto `03-traseira-diagonal.jpeg`, zoom 1.5→1.62
- 14.23 s: Topo e traseira com a etiqueta. · foto `04-traseira-topo-etiqueta.jpeg`, zoom 1.5→1.62

- Tela 0.4–12.07 s: PRECISA DE MAIS TEMPO? · Só o essencial / no nobreak · Gravador, fonte ou switch e roteador
- Tela 12.12–18.67 s: MENOS CONSUMO · Mais / autonomia
- Tela 18.72–32.9 s: SEM BATERIA EXTERNA · Muito mais tempo: / nobreak maior · Recarga completa: até 10 h

> [conversando] E se vinte e poucos minutos não forem suficientes pra você? Tem três caminhos. Primeiro: ligue no nobreak só o que é essencial pro sistema. Nada de televisão ou computador junto. Segundo: lembre que menos consumo é mais tempo, então o número que vale é o do seu sistema, medido. E terceiro: esse modelo não tem conector pra bateria externa. Se você precisa de muito mais tempo, o caminho é um nobreak maior. E não esquece da recarga: até dez horas pra completar.

### C13 · Como descobrir o consumo do seu sistema (7:13, 39.733 s, animacao)

**Enquadramento:** Animação 2D (guia, sem leitura): medidor de tomada; tomada → medidor → régua com gravador, switch e roteador; à noite com o infravermelho; ler o visor (sem valor); calculadora; folga até 300 W.

- 39.733 s: Guia animado.

- Tela 0.4–9.68 s: COMO MEDIR O SEU · GUIA · Medidor / de tomada
- Tela 9.63–13.77 s: PASSO 1 · Na tomada / da parede
- Tela 13.72–19.64 s: PASSO 2 · O sistema / no medidor
- Tela 19.59–27.83 s: PASSO 3 · Leia à noite, / com IR ligado
- Tela 27.78–34.16 s: PASSO 4 · Watts na / calculadora
- Tela 34.11–39.73 s: DEIXE FOLGA · Longe dos / 300 W

> [explicando] E como saber o consumo do seu sistema? O jeito mais simples é um medidor de energia de tomada, aquele que fica entre a tomada e o aparelho. Passo um: ligue o medidor na tomada da parede. Passo dois: ligue no medidor a régua com tudo do sistema: gravador, fonte ou switch e roteador. Passo três: com tudo funcionando, de preferência à noite, com o infravermelho das câmeras ligado, leia o valor em watts. Passo quatro: coloque esse número na calculadora de autonomia do fabricante. E deixe folga: não trabalhe colado no limite de trezentos watts.

## Instalação e resumo

### C14 · Onde instalar (7:53, 28.7 s, fotos-reais)

**Enquadramento:** Lateral com as grades de ventilação em plano grande, depois macro da grade.

- 7.33 s: Lateral com as grades. · foto `09-lateral-2.jpeg`, zoom 1.5→1.6
- 21.37 s: Macro da grade de ventilação. · foto `09-lateral-2.jpeg`, zoom 2.5→2.7

- Tela 0.4–15.87 s: ONDE INSTALAR · Ventilado, / grades livres · Ficha: 0 a 40 °C, umidade sem condensação
- Tela 15.92–28.7 s: O QUE LIGAR · Gravador, fonte / e roteador · Nada de motor, laser ou fonte PFC

> [conversando] Na hora de instalar: deixe o nobreak num lugar ventilado, com as grades das laterais livres. A ficha pede temperatura entre zero e quarenta graus e umidade sem condensação. Coloque perto do gravador, já que o cabo tem um metro. E ligue nele só o que importa pro sistema: gravador, fonte ou switch das câmeras e o roteador. Quando a luz voltar, ele religa sozinho, sem precisar de ninguém no local.

### C15 · Resumo e chamada (8:21, 25.167 s, fotos-reais)

**Enquadramento:** Frente em plano grande com push-in; resumo curto; chamada para comentar e cftvclube.com.br.

- 10.18 s: Diagonal, push-in. · foto `05-frente-diagonal.jpeg`, zoom 1.5→1.66
- 14.987 s: Frente, push-in final. · foto `06-frente.jpeg`, zoom 1.62→1.75

- Tela 0.4–10.18 s: RESUMINDO · Calcule, meça / e deixe folga. · O tempo depende do consumo
- Tela 10.23–25.17 s: COMENTA AQUI EMBAIXO · Quanto tempo / as suas aguentam? · cftvclube.com.br

> [animado] Resumindo: o nobreak segura o sistema gravando quando a luz cai, e o tempo depende do consumo. Use a calculadora, meça o seu e deixe folga. E aí: quanto tempo as câmeras da sua casa ou da sua empresa aguentam sem luz? Comenta aqui embaixo. Mais dicas em cftvclube ponto com ponto br.
