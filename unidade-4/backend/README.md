# API — Pergunte aos Jogadores

Backend em FastAPI para o Trabalho da Unidade 4 (RAG sobre reviews da Steam).
O front-end (HTML/CSS/JS) é construído à parte, consumindo essas rotas.

## Como rodar

```bash
pip install -r requirements.txt

cp unidade-4/backend/.env.example unidade-4/backend/.env

cd unidade-4/backend
uvicorn app:app --reload --port 8000
```

Documentação interativa (testar as rotas no navegador, sem escrever código):
**http://localhost:8000/docs**

`/api/search` e `/api/games` funcionam sem chave configurada. Só `/api/ask`
precisa da `ANTHROPIC_API_KEY` (porque chama a API da Anthropic de verdade).

## Rotas

### `GET /api/health`
Checagem simples, pra o front-end confirmar que o backend está no ar.

```json
{ "status": "ok", "ask_configured": true }
```

### `GET /api/games`
Estatísticas da base (pra popular um cabeçalho, por exemplo).

```json
{
  "total_documents": 886,
  "games": ["Among Us", "Counter-Strike 2", "It Takes Two", "Rocket League", "Stardew Valley"],
  "documents_per_game": { "Counter-Strike 2": 134, "Stardew Valley": 210, "...": "..." },
  "language": "english"
}
```

### `POST /api/search`
Só recuperação (sem IA, sem custo). Pontuação por TF-IDF pré-calculado.

**Corpo da requisição:**
```json
{ "query": "hackers and cheaters ruining the game", "k": 5 }
```

**Resposta:**
```json
{
  "query": "hackers and cheaters ruining the game",
  "results": [
    {
      "id": "235693897",
      "appid": 730,
      "game": "Counter-Strike 2",
      "voted_up": false,
      "text": "cheaters in evrey game. ♥♥♥♥ off valve",
      "score": 1.0
    }
  ]
}
```

### `POST /api/ask`
Busca + geração (RAG): recupera reviews relevantes e pede pro Claude
sintetizar uma resposta só com base nelas. **Essa rota gasta créditos da
API da Anthropic a cada chamada.**

**Corpo da requisição:**
```json
{ "query": "o que os jogadores acham dos hackers no CS2?", "k": 5 }
```

**Resposta:**
```json
{
  "query": "o que os jogadores acham dos hackers no CS2?",
  "answer": "As reviews mostram bastante frustração com cheaters...",
  "model": "claude-opus-5-5",
  "sources": [ /* mesma estrutura do /api/search */ ]
}
```

Erros possíveis: `404` (nenhuma review relevante achada), `503` (chave não
configurada), `429` (limite de requisições da Anthropic), `502` (erro de
conexão/autenticação com a Anthropic).

## Exemplos de chamada (pro front-end em JS puro)

```js
// busca sem IA (grátis)
const res = await fetch("http://localhost:8000/api/search", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ query: "vale a pena jogar com amigos", k: 5 }),
});
const data = await res.json();

// pergunta com resposta gerada (gasta API)
const res2 = await fetch("http://localhost:8000/api/ask", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ query: "vale a pena jogar com amigos" }),
});
const data2 = await res2.json();
```

## Sobre o modelo e custo

Por padrão, `/api/ask` usa `claude-opus-5-5` ($4 / $20 por milhão de tokens
de entrada/saída). Cada pergunta usa poucos tokens (a pergunta + 5 reviews
curtas), então o custo por chamada é baixo, mas se for testar muito, dá pra
trocar pra um modelo bem mais barato só mudando o `.env`:

| Modelo | `ANTHROPIC_MODEL` | Preço (entrada/saída por milhão de tokens) |
|---|---|---|
| Opus 5.5 (padrão) | `claude-opus-5-5` | $4 / $20 |
| Sonnet 5.5 | `claude-sonnet-5-5` | $2 / $10 |
| Haiku 5.5 | `claude-haiku-5-5` | $0.10 / $0.50 |

Pra uma tarefa simples como essa (resumir 5 trechos curtos numa resposta de
poucas frases), o Haiku já deve dar conta bem — vale testar os dois e
comparar na seção de discussão crítica do trabalho.

## Arquivos

- `app.py` — rotas da API (FastAPI).
- `retrieval.py` — busca por TF-IDF, lê `../search_index.json` (gerado em
  `unidade-4/02_indice_busca.ipynb`).
- `.env.example` — modelo de configuração; copie para `.env` (nunca commitado).
