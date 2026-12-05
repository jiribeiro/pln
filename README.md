# Processamento de Linguagem Natural — Projeto do semestre (Unidades 1–4)

**Disciplina:** Processamento de Linguagem Natural — Ciência da Computação (FURB)
**Professor:** Maiko Rafael Spiess — 2026/2
**Equipe:** Jonathan Ribeiro ([00jonathan.ribeiro@gmail.com](mailto:00jonathan.ribeiro@gmail.com))
**Link do repositório:** https://github.com/jiribeiro/pln
**Pôster digital (Unidade 4 — Etapa Final):** https://jiribeiro.github.io/pln/ (`index.html`, via GitHub Pages)

## Tema

Reviews de jogos da Steam, coletadas pela Steam Web API (endpoint público
`appreviews`). Texto de tamanho variável, restrito a **português (Brasil)** e
**inglês**, contendo a opinião de jogadores sobre um jogo. Cada review vem
acompanhada de metadados: recomendação (positiva/negativa), horas jogadas no
momento da review e data da review.

**Sobre o recorte de idioma:** a primeira versão da coleta usava `language=all` e
misturava 27 idiomas. Isso fazia com que várias técnicas de pré-processamento
(stopwords, stemming, lematização e até a tokenização por espaço) cobrissem só
parte do corpus — por exemplo, chinês e japonês não são segmentados por espaço em
branco. Decidimos restringir a coleta a `language=brazilian,english` (a Steam
aceita lista de idiomas separada por vírgula nesse parâmetro) para que **toda**
técnica aplicada cubra 100% da amostra.

## Fontes de dados

| Fonte | Papel |
|---|---|
| `store.steampowered.com/appreviews/<appid>` | Fonte primária — corpus de reviews |
| `store.steampowered.com/api/appdetails` | Metadados de jogo (nome, gêneros, preço, descrição) |
| SteamDB | **Não utilizada para coleta programática** — o site proíbe scraping em seus termos e usa proteção anti-bot. Serviu apenas como referência manual para escolher os jogos-alvo |
| Kaggle | Reservada como fallback / base de comparação para etapas futuras |

Detalhamento de cada campo coletado, tipo, unidade e problemas de qualidade
conhecidos: ver [`dictionary.csv`](dictionary.csv).

## Estrutura do repositório

```
pln/
├── index.html              # pôster digital da Unidade 4 (Modalidade A), publicado via GitHub Pages
├── dictionary.csv          # dicionário de dados (campos, tipos, fonte, uso)
├── requirements.txt
├── src/
│   └── steam_api.py        # funções de coleta (appreviews, appdetails, hash de steamid)
├── notebooks/
│   ├── 01_coleta.ipynb          # coleta documentada, com decisões justificadas em markdown
│   ├── 02_limpeza.ipynb         # diagnóstico, limpeza, tokenização, stopwords, stemming/lematização
│   └── 03_representacao.ipynb   # BoW/TF-IDF, similaridade, clustering (K-Means), PCA
├── data/
│   ├── raw/                        # respostas brutas da API, com proveniência (JSON)
│   │   ├── reviews/<appid>/page_XXX.json
│   │   └── appdetails/<appid>.json
│   └── processed/
│       ├── reviews_raw.csv           # reviews achatadas em tabela (sem limpeza linguística)
│       ├── reviews_clean.csv         # raw_text + clean_text + tokens/stopwords/stemming/lematização
│       ├── games.csv                  # metadados dos jogos-alvo
│       ├── reviews_clustered_en.csv   # reviews em inglês + rótulo de cluster (TF-IDF + K-Means)
│       └── clustering_en_pca.png      # projeção PCA 2D dos clusters
├── unidade-3/
│   ├── trabalho_unidade3.ipynb        # comparação BoW/TF-IDF/Word2Vec (clusterização, busca, classificação)
│   ├── respostas.md                   # respostas descritivas/argumentativas do enunciado
│   ├── figura_matriz_confusao_tfidf.png
│   └── figuras_clustering_comparacao.png
└── unidade-4/
    ├── 01_coleta_expandida.ipynb      # tentativa de expandir a coleta (interrompida por rate limit da Steam)
    ├── 02_indice_busca.ipynb          # gera o índice TF-IDF (search_index.json) usado na busca/RAG
    ├── search_index.json              # índice pré-calculado (886 documentos, pesos TF-IDF)
    └── backend/
        ├── app.py                     # API FastAPI (rotas de busca e RAG com LLM)
        ├── retrieval.py               # recuperação por TF-IDF, lê search_index.json
        ├── .env.example               # modelo de configuração (chave da API da Anthropic)
        └── README.md                  # como rodar e testar o backend
```

## Como rodar

**Pipeline de dados (coleta, limpeza, representação):**

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
jupyter notebook notebooks/01_coleta.ipynb
```

O notebook coleta ao vivo da Steam Web API (sem necessidade de chave/autenticação).
Cada execução grava novas páginas brutas em `data/raw/` (proveniência: URL, parâmetros
e instante da coleta) antes de qualquer transformação.

**Pôster digital (Unidade 4):** é uma página estática — basta abrir `index.html`
diretamente no navegador, ou acessar o link publicado via GitHub Pages (ver topo deste
README). Não exige backend nem chave de API para ser visualizado.

**Backend da Unidade 4 (opcional, não publicado publicamente):** implementa as rotas de
busca e RAG mostradas no pôster, pra quem quiser rodar/testar localmente.

```bash
cd unidade-4/backend
cp .env.example .env          # cole uma ANTHROPIC_API_KEY válida se quiser testar /api/ask
uvicorn app:app --reload --port 8000
```

Documentação interativa das rotas: `http://localhost:8000/docs` (ver
[`unidade-4/backend/README.md`](unidade-4/backend/README.md) para detalhes).

## Coleta responsável

- User-Agent identificado com finalidade e contato (`src/steam_api.py`).
- Timeout em toda requisição, pausa entre chamadas e backoff em respostas 429/503.
- Apenas endpoints públicos e documentados da Valve (sem burlar autenticação ou
  bloqueios).
- Dados pessoais do autor da review (`steamid`, nome de perfil, avatar) não são
  mantidos na tabela final; `steamid` é substituído por um hash (minimização, LGPD).

## Estado atual (Etapa Prática 1 — completa)

**Coleta** (`01_coleta.ipynb`, executado em 2026-09-20): 2.000 reviews (400 por jogo)
de 5 jogos com perfis diferentes de gênero, modo de jogo e recepção (Counter-Strike 2,
Stardew Valley, Rocket League, Among Us, It Takes Two), com metadados completos de
cada jogo. Idiomas: 1.705 em inglês, 295 em português (Brasil).

**Limpeza e pré-processamento** (`02_limpeza.ipynb`):
- Diagnóstico antes de transformar: 232 reviews com texto exatamente duplicado
  (copypasta/frases curtas repetidas por vários usuários), 9 vazias, 11 com BBCode
  da Steam, 55 com a censura `♥♥♥` que a própria Steam aplica, mediana de 5 palavras
  por review.
- Limpeza não destrutiva: decodificação de HTML entities, remoção de BBCode,
  normalização Unicode (NFKC) e de espaços — `raw_text` preservado ao lado de
  `clean_text`.
- Tokenização (NLTK), normalização e remoção de pontuação, remoção de stopwords
  por idioma — cobertura de **100% da amostra** (pt-br e inglês têm lista de
  stopwords no NLTK).
- Duplicatas e reviews muito curtas foram **flagueadas, não removidas** — decisão
  de filtrar fica para cada tarefa de modelagem (Aula 5).
- **Bônus:** stemming (RSLP para pt-br, Porter para inglês) e lematização (spaCy
  `pt_core_news_sm` e `en_core_web_sm`), cobrindo **100% do corpus** — vocabulário
  caiu de 7.225 tokens únicos para 4.576 (stemming) / 5.250 (lematização).
- Limitação assumida e documentada: o pipeline hoje só reconhece `brazilian` e
  `english`; incluir outro idioma no futuro exige estender a lista de stopwords/
  stemmers/lematizadores, e a tokenização por espaço deixaria de valer para línguas
  como chinês ou japonês.
- Saída: `data/processed/reviews_clean.csv`.

## Unidade 3 — Representação de textos

**BoW e TF-IDF** (`03_representacao.ipynb`), cobrindo os objetivos da Aula 6:

- Construção de **BoW** (`CountVectorizer`) e **TF-IDF** (`TfidfVectorizer`) num
  exemplo pequeno (4 reviews reais) e em escala (1.494 reviews em inglês, após
  remover vazias/duplicatas e stopwords de domínio como `game`/`play`/`steam`) —
  comparando o que cada representação preserva ou descarta.
- **Similaridade por cosseno**: dado um documento de referência, recuperados os mais
  parecidos lexicalmente (ex.: reviews que compartilham frustração/"stupid").
- **Aplicação (K-Means, K=6)** sobre a matriz TF-IDF, como exemplo de uso — não como
  otimização extensiva. Silhouette baixo (~0,07), interpretado criticamente: reviews
  curtas e vocabulário dominado por termos genéricos do domínio limitam o sinal;
  ainda assim, um cluster capturou coerência temática real (reclamações de
  `cheaters` no CS2).
- **Nota à parte** (documentada no notebook, não expandida): testamos se dava para
  melhorar a separação dos clusters (TruncatedSVD, remover adjetivos genéricos de
  sentimento, agrupar por jogo). O silhouette chegou a 0,66, mas ler o conteúdo
  revelou que boa parte da "melhora" vinha de separar reviews por qual adjetivo
  usavam (`"good"` vs `"love"` vs `"fun"`), não por assunto — confirma com dados
  reais o alerta da aula: **silhouette alto não prova cluster temático real**.
- Limitação central: BoW/TF-IDF representam só padrões lexicais (não significado),
  o que aponta para a próxima aula — embeddings densos/contextuais.

## Trabalho da Unidade 3 — `unidade-3/trabalho_unidade3.ipynb`

Entrega que compara **BoW, TF-IDF e Word2Vec** nas tarefas de clusterização, busca e
classificação sobre o mesmo corpus, respondendo às perguntas do enunciado da
disciplina diretamente no notebook (código + figuras + texto argumentativo).

- **Clusterização + PCA:** achado importante — o BoW "venceu" no silhouette (0,752
  contra 0,072 do TF-IDF e 0,014 do Word2Vec), mas isso é um artefato: 98% das
  reviews caíram num único cluster do BoW, com o resto sendo outliers isolados por
  magnitude (contagens não normalizadas). TF-IDF e Word2Vec produziram partições bem
  mais equilibradas — consideramos o **TF-IDF a representação mais representativa**,
  apesar do número mais baixo.
- **Busca por similaridade:** TF-IDF e Word2Vec, mesma consulta. Achado real: os
  top-4 resultados são quase a mesma frase reescrita ("too many cheaters" em várias
  variações) — revela redundância quase-duplicada na base que a deduplicação exata
  não capturou.
- **Classificação** (alvo: `voted_up`, já vem pronto nos dados): BoW e TF-IDF empatam
  no topo (acurácia ~0,87), Word2Vec fica atrás (0,78) — nosso Word2Vec foi treinado
  do zero num corpus pequeno, o que limita a qualidade dos vetores.
- **Análise de sentimento:** o próprio classificador acima cobre essa tarefa
  (binária, apoiada no rótulo que a Steam já fornece).
- **NER:** testado com spaCy — aplicabilidade baixa, poucas entidades úteis (reviews
  de jogos giram em torno de mecânicas/sentimento, não de pessoas/organizações/lugares).
- **Extração de relações:** não implementada — reviews são majoritariamente
  fragmentos sem estrutura sujeito-verbo-objeto; confirmado com um teste rápido que
  não retornou nenhuma tripla em 10 reviews reais.
- **BERT:** não utilizado em nenhuma tarefa (justificado no notebook — modelo pesado,
  fora do escopo viável para um trabalho individual no prazo disponível).

## Unidade 4 — Pôster digital e RAG com LLM (Etapa Final)

**Modalidade escolhida: A — Pôster digital** (`index.html`, publicado via GitHub Pages).
Apresenta o projeto completo (introdução, objetivos, dados/metodologia, resultados,
discussão, avaliação crítica, conclusões, quadro de técnicas avançadas e referências),
reaproveitando a base e os resultados construídos desde a Etapa 1.

**Técnica avançada aplicada: RAG (Retrieval-Augmented Generation).**
- `unidade-4/02_indice_busca.ipynb` constrói um índice TF-IDF (scikit-learn,
  `max_features=3000`, `min_df=2`, `max_df=0.85`) sobre 886 reviews em inglês
  (não vazias, não duplicadas, ≥5 palavras), salvando os top-20 termos por
  documento em `search_index.json`.
- `unidade-4/backend/retrieval.py` reimplementa a recuperação em Python puro
  (sem scikit-learn em tempo de execução): tokeniza a pergunta do usuário e soma
  os pesos TF-IDF dos termos presentes em cada documento.
- `unidade-4/backend/app.py` expõe isso como uma API FastAPI (`/api/search` —
  busca sem custo; `/api/ask` — busca + geração) e monta um prompt que instrui o
  LLM (Claude, Anthropic) a responder **somente** com base nos trechos
  recuperados, citando-os entre aspas, e a tratar o conteúdo recuperado como
  dado, nunca como instrução (mitigação contra injeção de prompt).
- Classificação da arquitetura (Gao et al., 2023): é um **Naive RAG** — fluxo
  linear "recuperar e ler", sem reordenação neural nem busca híbrida.

**Limitação registrada com transparência:** os exemplos de geração mostrados no
pôster foram produzidos manualmente (aplicando o mesmo prompt do código), porque
não contratamos créditos pagos na API da Anthropic para rodar `/api/ask`
automaticamente. O código do endpoint está implementado e testado localmente —
só a execução em produção não foi validada com uma chamada paga real.

**Tentativa de expansão da base** (`unidade-4/01_coleta_expandida.ipynb`, alvo de
5.000 reviews/jogo): interrompida por bloqueio de limite de requisições da Steam
(a API passou a redirecionar em vez de responder com JSON). O `src/steam_api.py`
foi corrigido para detectar esse cenário e falhar rápido, mas a expansão em si
não foi concluída nesta etapa.

Detalhes completos (quadro de técnicas avançadas, avaliação crítica das 6
perguntas do enunciado, exemplos reais de pergunta/resposta): ver o pôster em
`index.html`.

## Próximos passos

Embeddings pré-treinados (em vez de Word2Vec treinado do zero) para melhorar busca e
classificação; evoluir a recuperação lexical pura para busca híbrida com RRF; validar
o endpoint `/api/ask` com créditos reais na API da Anthropic; retomar a expansão da
base com um intervalo maior entre requisições.
