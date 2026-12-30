# Video Factory Protemaxxi

Fábrica de vídeos 2D da Protemaxxi: personagens, roteiros e vozes (ElevenLabs).

## Estrutura

- `personagens/` — elenco fixo dos vídeos.
  - `personagens.json` — ficha de cada personagem: visual, personalidade e voz (prompt do Voice Design, configurações e `voice_id`).
  - `svg/` — desenho 2D de cada personagem, com grupos nomeados (`olhos`, `boca`, `braco-esq`, `braco-dir`, `cabeca`...) para animação.
  - `folha.html` — página de revisão com todos lado a lado (abrir no navegador).
- `ferramentas/gerar_personagens.py` — gera os SVGs e a folha. Para mudar um personagem, edite a função dele e rode:

  ```
  python ferramentas/gerar_personagens.py
  ```
- `cenarios/` — cenários 2D (1920x1080) no mesmo estilo dos personagens.
  - `cenarios.json` — nome, descrição, personagens sugeridos e `chao_y` (altura onde ficam os pés).
  - `svg/` — loja (interior e painel de demonstração), estoque/expedição, fachada, casa da Fernanda, casa do Seu Antônio, campo do instalador e central de suporte.
  - `folha.html` — revisão de todos os cenários.
- `ferramentas/gerar_cenarios.py` — gera os cenários e a folha.
- `produtos/` — fotos reais e ficha de cada produto (uma pasta por produto, com `produto.json` e `fotos/`).
- `assets/marca/` — ícone e logotipo da Protemaxxi usados nos uniformes.
- `ferramentas/video.py` — motor dos vídeos: rasteriza cenários e personagens no Chrome, anima boca (pelo áudio) e piscadas, move a câmera virtual, desenha legendas e cartões e codifica o MP4.
- `ferramentas/fabrica.py` — fábrica por roteiro declarativo: a partir do vídeo 03, um vídeo é só o `roteiro.json` (cenas, falas, câmera e cartões) e um `montagem.py` curto. Instruções no topo do arquivo.
- `ferramentas/cartoes_demo.py` — cartões animados de demonstração (gravador apitando, teste da lanterna, loop de terra, código fixo e rolante, potência do PoE, faixas do Wi-Fi, lista de acessos). O `montagem.py` do vídeo passa os que usa para `produzir`.
- `ferramentas/curto_real.py` — cenas reais nos Shorts (a partir do 38): foto grande do produto, take pronto ou animação 2D vertical (`longo_anim.py`), com o texto na linguagem verde do carrossel.
- `ferramentas/longo2d.py` — versão 2D do vídeo longo (padrão dos Shorts): cenário 2D, Vinícius apresentando e o produto recortado de `produtos/<produto>/recortes/`. `--audio <pasta>` gera `corte-2d-vN-final.mp4`.
- `ferramentas/longo.py` — vídeos longos horizontais (16:9), separado do motor dos Shorts: lê `videos/<slug>/roteiro.json` (clipes por categoria: take de bancada, clipe ChatGPT marcado como simulação, fotos reais e gráfico) e gera o corte-base com espaços marcados (`saida/<slug>/corte-base.mp4`), a `timeline.png` e o `roteiro.md` de leitura. Com `--audio <pasta>` (falas por clipe em `saida/<slug>/<pasta>/<id>.wav|mp3`) mixa a narração e gera o MP4 final 1080p H.264/AAC (`corte-base-vN-final.mp4`).
- `videos/<slug>/` — um vídeo por pasta:
  - `roteiro.json` — falas (personagem, cena e texto com a direção de tom para o `eleven_v4`).
  - `montagem.py` — coreografia: câmera, posição dos personagens, cartões e legendas.

## Vídeos

Precisa de Google Chrome, Python com `pillow`, `numpy` e `imageio-ffmpeg` (`pip install pillow numpy imageio-ffmpeg`).

1. Gere cada fala do `roteiro.json` no ElevenLabs com a voz do personagem e salve em `saida/<slug>/audio/f01.mp3`, `f02.mp3`...
2. Revise alguns quadros: `python videos/<slug>/montagem.py --quadros 3,20,45`
3. Gere o vídeo: `python videos/<slug>/montagem.py` → `saida/<slug>/video.mp4` (a pasta `saida/` não vai para o Git).

| Vídeo | Tema | Duração |
|---|---|---|
| `01-configura-na-bancada` | Instalador: configurar a câmera Wi-Fi na bancada antes de fixar no alto | ~1 min |
| `02-poe-um-cabo-so` | Caio (suporte) explica o PoE com o switch HAIZ HZ-1006P-EA2 | ~1 min |
| `03-erro-cabo-cca` | Erro de instalador #2: cabo CCA faz a câmera reiniciar à noite | ~55 s |
| `04-gravador-cheio` | Caio e Seu Antônio: 3 ajustes para o gravador guardar mais dias sem trocar o HD | ~1 min |
| `05-erro-infravermelho` | Erro de instalador #3: imagem branca à noite por reflexo do infravermelho | ~58 s |
| `06-loja-no-celular` | Seu Antônio e Caio: ver a loja no celular em 3 passos | ~51 s |
| `07-fernanda-viajou` | Fernanda e Caio: detecção de pessoa x detecção de movimento | ~50 s |
| `08-kit-ou-sob-medida` | Rodrigo e Fernanda na loja: kit pronto x sistema sob medida | ~55 s |
| `09-erro-conector-rj45` | Erro de instalador #4: conector mal crimpado (instalador) | ~1 min |
| `10-camera-falsa` | Câmera falsa vale a pena? (cliente) | ~1 min |
| `11-erro-agua-no-conector` | Erro de instalador #5: água no conector (instalador) | ~1 min |
| `12-compartilhar-acesso` | Compartilhar as câmeras sem passar a senha (cliente) | ~1 min |
| `13-erro-camera-alta` | Erro de instalador #6: câmera alta demais (instalador) | ~1 min |
| `14-falar-pela-camera` | Falar com o entregador pela câmera (cliente) | ~1 min |
| `15-erro-ip-repetido` | Erro de instalador #7: IP repetido (instalador) | ~1 min |
| `16-wifi-ou-cabo` | Câmera Wi-Fi ou com cabo? (cliente) | ~1 min |
| `17-erro-sem-etiqueta` | Erro de instalador #8: cabo sem etiqueta (instalador) | ~1 min |
| `18-faltou-luz-nobreak` | Faltou luz e a câmera apagou (cliente) | ~1 min |
| `19-erro-fonte-fraca` | Erro de instalador #9: fonte fraca (instalador) | ~1 min |
| `20-erro-senha-padrao` | Erro de instalador #10: senha de fábrica (instalador) | ~1 min |
| `21-erro-contra-o-sol` | Erro de instalador #11: câmera contra o sol (instalador) | ~1 min |
| `22-erro-cabo-com-energia` | Erro de instalador #12: cabo de rede junto com energia (instalador) | ~1 min |
| `23-lente-28-ou-36` | Lente 2.8 ou 3.6 mm: qual usar onde? (instalador) | ~1 min |
| `24-alerta-toda-hora` | O celular apita toda hora (cliente) | ~1 min |
| `25-baixar-video-do-dia` | Como achar e baixar o vídeo de um dia (cliente) | ~1 min |
| `26-colorida-ou-infravermelho` | Câmera colorida à noite ou infravermelho? (cliente) | ~1 min |
| `27-quantas-cameras` | Quantas câmeras a minha casa precisa? (cliente) | ~1 min |
| `28-levaram-o-gravador` | Levaram o gravador junto (cliente) | ~1 min |
| `29-erro-sem-testar-gravacao` | Erro de instalador #13: entregar sem testar a gravação (instalador) | ~1 min |
| `30-erro-raio-sem-nobreak` | Erro de instalador #14: raio, aterramento e nobreak (instalador) | ~1 min |
| `31-erro-teia-de-aranha` | Erro de instalador #15: a teia de aranha que vira fantasma (instalador) | ~1 min |
| `32-hd-de-vigilancia` | HD de computador ou HD de vigilância? (instalador) | ~1 min |
| `33-erro-data-e-hora` | Erro de instalador #16: data e hora erradas (instalador) | ~1 min |
| `34-internet-caiu` | A internet caiu: a câmera continua gravando? (cliente) | ~1 min |
| `35-cartao-ou-gravador` | Câmera com cartão de memória ou com gravador? (cliente) | ~1 min |
| `36-camera-pet` | Câmera para ficar de olho no pet (cliente) | ~1 min |
| `37-camera-com-sirene` | Câmera com sirene e luz que espanta (cliente) | ~1 min |
| `38-acabou-a-luz-ainda-grava` | Acabou a luz: a câmera ainda grava? Fotos reais do ATTIV 600 VA (cliente) | ~52 s |
| `39-erro-roteador-fora-do-nobreak` | Erro de instalador #17: roteador fora do nobreak (instalador) | ~46 s |
| `40-erro-sem-caixa-de-passagem` | Erro de instalador #18: emenda sem caixa de passagem (instalador) | ~40 s |
| `41-camera-embacou-na-chuva` | Choveu e a câmera embaçou (cliente) | ~40 s |
| `42-erro-gravador-no-armario` | Erro de instalador #19: gravador trancado no armário (instalador) | ~40 s |
| `43-taparam-a-camera` | Taparam a câmera e eu nem soube (cliente) | ~40 s |
| `44-erro-camera-filmando-o-vizinho` | Erro de instalador #20: câmera filmando o vizinho (instalador) | ~40 s |
| `45-alerta-so-no-portao` | Alerta só quando alguém passa do portão (cliente) | ~40 s |
| `46-cabo-passou-de-100-metros` | Cabo de rede passou de 100 metros (instalador) | ~40 s |
| `47-escuro-so-o-primeiro-metro` | No escuro, só aparece o primeiro metro (cliente) | ~40 s |
| `48-ler-a-placa-do-carro` | Dá pra ler a placa do carro? (instalador) | ~40 s |
| `49-camera-2mp-ou-4mp` | Câmera de 2 MP ou de 4 MP: vale pagar mais? (cliente) | ~40 s |
| `50-gravador-apitando` | O gravador não para de apitar (instalador) | ~45 s |
| `51-camera-escondida-no-aluguel` | Tem câmera escondida no aluguel de férias? (cliente) | ~45 s |
| `52-faixa-subindo-na-imagem` | Tem uma faixa subindo na imagem (instalador) | ~45 s |
| `53-vai-viajar-testa-antes` | Vai viajar? Testa as câmeras antes (cliente) | ~50 s |
| `54-trocaram-a-internet` | Trocaram a internet e as câmeras sumiram (instalador) | ~46 s |
| `55-clonaram-o-controle` | Clonaram o controle do meu portão (cliente) | ~40 s |
| `56-erro-potencia-do-poe` | Erro de instalador #21: potência do switch PoE (instalador) | ~44 s |
| `57-camera-nao-acha-o-wifi` | A câmera nova não acha o meu Wi-Fi (cliente) | ~42 s |
| `58-pela-metade-do-preco` | "O outro faz pela metade do preço" (instalador) | ~39 s |
| `59-quem-ainda-ve-as-cameras` | Quem ainda vê as suas câmeras? (cliente) | ~43 s |

Todo vídeo termina com uma **chamada para interação**: o personagem faz uma pergunta e pede para comentar (cartão `comenta` no roteiro), e o cartão final mostra "Comenta aqui embaixo!" e o site **cftvclube.com.br**.

## Elenco

| Personagem | Papel | Voz |
|---|---|---|
| Vinícius | Apresentador geral | voz clonada do próprio Vinícius |
| Marcão | Instalador | masculina, 40-45, grave e calma |
| Rodrigo | Vendedor | masculina, 30-35, carismática |
| Luana | Estoquista | feminina, 24-28, enérgica |
| Caio | Suporte técnico | masculina, 25-28, nerd e didática |
| Seu Antônio | Cliente (comerciante) | masculina, 60-68, rouca e desconfiada |
| Fernanda | Cliente (moradora e empreendedora) | feminina, 32-38, clara e decidida |

## Vozes (ElevenLabs)

Todos os personagens já têm `voice_id` no `personagens.json`: o Vinícius usa a voz clonada, e os outros usam vozes brasileiras da biblioteca do ElevenLabs. Gere as falas com o modelo `eleven_v4` e comece cada fala com uma direção de tom entre colchetes, ex.: `[calmo, conversando]`.

Para trocar uma voz, troque o `voice_id` na ficha do personagem. O `prompt_voice_design` descreve o perfil de voz buscado e serve para procurar outra na biblioteca ou criar uma no Voice Design.

A chave da API fica no `.env` (`ELEVENLABS_API_KEY=...`), que nunca vai para o Git: este repositório é público.
