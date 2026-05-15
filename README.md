# Video Cut API

API para baixar vídeos do YouTube, sugerir cortes virais usando Google Gemini, e gerar clipes otimizados para Shorts/Reels/TikTok.

**Stack:** Python 3.12+ · FastAPI · Google Gemini API · yt-dlp · ffmpeg

---

## Requisitos

| Ferramenta | Como verificar | Instalação |
|---|---|---|
| Python ≥ 3.12 | `python --version` | [python.org](https://python.org) |
| yt-dlp | `yt-dlp --version` | `scoop install yt-dlp` ou [github.com/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| ffmpeg | `ffmpeg -version` | `scoop install ffmpeg` ou [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) |
| Chave Google Gemini | — | [aistudio.google.com](https://aistudio.google.com/app/apikey) |

---

## Quick Start

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Configurar chave do Gemini
echo GEMINI_API_KEY=sua_chave_aqui > .env

# 3. Iniciar servidor
python -m uvicorn main:app --reload

# 4. Abrir Swagger
# http://127.0.0.1:8000/docs
```

Ou clique duas vezes em `run.bat`.

---

## Estrutura do Projeto

```
API/
├── main.py                        # FastAPI app + inclusão das rotas
├── config.py                      # Settings via pydantic-settings
├── schemas.py                     # Todos os Pydantic models
├── requirements.txt               # Dependências Python
├── run.bat                        # Atalho para iniciar servidor
├── .env                           # GEMINI_API_KEY (gitignorado)
├── .gitignore
├── routers/
│   ├── trending.py                # GET /trending
│   ├── download.py                # POST /download, /download/batch
│   ├── cuts.py                    # POST /cuts/suggest, /cut
│   └── pipeline.py                # POST /pipeline
├── services/
│   ├── autocut_client.py          # HTTP client → AutoCutVideos
│   ├── downloader.py              # yt-dlp wrapper
│   ├── gemini_cutter.py           # Google Gemini → sugestão de cortes
│   └── ffmpeg_cutter.py           # ffmpeg → execução dos cortes
├── downloads/                     # Vídeos baixados (gitignorado)
└── clips/                         # Cortes gerados (gitignorado)
```

---

## Endpoints

### `GET /trending`

Proxy para o AutoCutVideos (`localhost:8080/api/videos/trending`).

**Parâmetros:**

| Parâmetro | Tipo | Default | Descrição |
|---|---|---|---|
| `max_results` | int (query) | 10 | Máximo de vídeos (1–50) |

**Resposta:** `list[VideoDTO]`

```json
[
  {
    "videoId": "NnvIwG0S8WE",
    "title": "Tennis Ball Cannon vs Human Strength",
    "channelTitle": "Mark Rober",
    "viewCount": 4392387,
    "likeCount": 96662,
    "publishedAt": "2026-05-14T13:00:44Z",
    "thumbnailUrl": "https://i.ytimg.com/vi/NnvIwG0S8WE/hqdefault.jpg",
    "videoUrl": "https://youtube.com/watch?v=NnvIwG0S8WE",
    "categoryId": "28"
  }
]
```

---

### `POST /download`

Baixa um vídeo por videoId. Tenta primeiro via AutoCutVideos; se falhar, baixa direto do YouTube.

**Body:**

```json
{ "videoId": "6Zy5VLcEbZc" }
```

**Resposta:**

```json
{
  "videoId": "6Zy5VLcEbZc",
  "title": "I Stranded 100 People In The Wilderness For $250,000",
  "filePath": "C:\\...\\downloads\\6Zy5VLcEbZc.mp4"
}
```

---

### `POST /download/batch`

Baixa todos os vídeos do trending do AutoCutVideos.

**Parâmetros:**

| Parâmetro | Tipo | Default | Descrição |
|---|---|---|---|
| `max_results` | int (query) | 10 | Quantos vídeos baixar |

**Resposta:** `list[DownloadResult]`

---

### `POST /cuts/suggest`

Envia URL do vídeo para o Google Gemini e recebe sugestões de cortes virais com timestamps, títulos, legendas e plataforma ideal.

**Body:**

```json
{
  "videoUrl": "https://youtube.com/watch?v=6Zy5VLcEbZc",
  "numCuts": 5
}
```

**Resposta:**

```json
{
  "videoUrl": "https://youtube.com/watch?v=6Zy5VLcEbZc",
  "videoId": "6Zy5VLcEbZc",
  "cuts": [
    {
      "titulo_sugerido": "O FIM da BOLHA Cripto? Não é o que você pensa!",
      "start": "01:15",
      "end": "02:25",
      "duracao": 70,
      "por_que_e_viral": "Gancho forte nos primeiros segundos com alto risco financeiro",
      "legenda": "Será que vem crash por aí? 😱 #Bitcoin #Cripto",
      "plataforma_ideal": "YouTube Shorts, TikTok"
    }
  ]
}
```

> ⚠️ O Gemini **não assiste** ao vídeo de fato — ele gera os timestamps com base no título/canal/conhecimento prévio. Os cortes podem não corresponder exatamente ao conteúdo real.

---

### `POST /cut`

Corta um vídeo já baixado nos timpoints especificados.

**Body:**

```json
{
  "videoId": "6Zy5VLcEbZc",
  "cuts": [
    {
      "titulo_sugerido": "O FIM da BOLHA Cripto?",
      "start": "01:15",
      "end": "02:25",
      "duracao": 70,
      "por_que_e_viral": "Gancho forte",
      "legenda": "#Bitcoin",
      "plataforma_ideal": "Shorts"
    }
  ]
}
```

**Resposta:** `list[CutResult]`

```json
[
  {
    "videoId": "6Zy5VLcEbZc",
    "clipPath": "C:\\...\\clips\\6Zy5VLcEbZc_cut_00.mp4",
    "start": "01:15",
    "end": "02:25",
    "duracao": 70,
    "titulo_sugerido": "O FIM da BOLHA Cripto?",
    "plataforma_ideal": "Shorts",
    "legenda": "#Bitcoin"
  }
]
```

> ⚠️ O vídeo precisa ter sido baixado primeiro via `POST /download` ou `POST /download/batch`.

---

### `POST /pipeline`

Workflow completo: puxa trending do AutoCutVideos → baixa todos → Gemini sugere cortes → ffmpeg corta.

**Parâmetros:**

| Parâmetro | Tipo | Default | Descrição |
|---|---|---|---|
| `max_results` | int (query) | 10 | Quantos vídeos processar |
| `num_cuts` | int (query) | 5 | Cortes por vídeo |

**Resposta:** `list[PipelineResult]`

```json
[
  {
    "videoId": "6Zy5VLcEbZc",
    "title": "I Stranded 100 People In The Wilderness For $250,000",
    "channelTitle": "MrBeast",
    "cuts": [
      {
        "videoId": "6Zy5VLcEbZc",
        "clipPath": "C:\\...\\clips\\6Zy5VLcEbZc_cut_00.mp4",
        "start": "01:15",
        "end": "02:25",
        "duracao": 70,
        "titulo_sugerido": "O FIM da BOLHA Cripto?",
        "plataforma_ideal": "YouTube Shorts, TikTok",
        "legenda": "Será que vem crash por aí?"
      }
    ]
  }
]
```

---

## Schemas

### ViralCut

| Campo | Tipo | Descrição |
|---|---|---|
| `titulo_sugerido` | string | Título clickbait honesto (≤ 60 chars) |
| `start` | string | Timestamp início no formato `MM:SS` |
| `end` | string | Timestamp fim no formato `MM:SS` |
| `duracao` | int | Duração em segundos (60–120) |
| `por_que_e_viral` | string | Explicação do potencial viral |
| `legenda` | string | Caption pronto para redes sociais |
| `plataforma_ideal` | string | Plataforma recomendada |

### CutResult

| Campo | Tipo | Descrição |
|---|---|---|
| `videoId` | string | ID do YouTube |
| `clipPath` | string | Caminho absoluto do arquivo de clipe |
| `start` | string | Timestamp início |
| `end` | string | Timestamp fim |
| `duracao` | int | Duração em segundos |
| `titulo_sugerido` | string | Título do corte |
| `plataforma_ideal` | string | Plataforma recomendada |
| `legenda` | string | Caption para redes sociais |

---

## Configuração

### `.env`

```ini
GEMINI_API_KEY=your_key_here
```

### Variáveis (via `config.py`)

| Variável | Default | Descrição |
|---|---|---|
| `gemini_api_key` | `""` | Chave da API Google Gemini |
| `autocut_base_url` | `http://localhost:8080` | URL do AutoCutVideos |
| `download_dir` | `downloads` | Pasta de downloads |
| `clips_dir` | `clips` | Pasta de clipes gerados |
| `gemini_model` | `gemini-2.5-flash` | Modelo Gemini |

Para sobrescrever qualquer variável, adicione no `.env`:

```ini
GEMINI_MODEL=gemini-2.5-pro
DOWNLOAD_DIR=C:\videos\downloads
```

---

## Integração com AutoCutVideos

A API se comunica com o [AutoCutVideos](https://github.com/GustavoGadelhaa/AutoCutVideos) (Java 21, Spring Boot, porta 8080) para obter a lista de vídeos em alta.

- `/download` tenta primeiro buscar o vídeo no trending do AutoCutVideos; se falhar, baixa direto do YouTube.
- `/pipeline` depende do AutoCutVideos para listar os vídeos a processar.
- `/cuts/suggest` e `/cut` funcionam independentemente.

Para iniciar o AutoCutVideos:

```bash
cd AutoCutVideos
echo youtube.api-key=SUA_CHAVE > src/main/resources/application-local.properties
./mvnw spring-boot:run
```

---

## Como Modificar / Estender

### Adicionar um novo endpoint

1. Crie um arquivo em `routers/` seguindo o padrão existente.
2. Importe e inclua no `main.py`:
   ```python
   from routers import meu_router
   app.include_router(meu_router.router, tags=["MeuRouter"])
   ```

### Trocar o modelo Gemini

Edite `config.py` ou adicione no `.env`:
```ini
GEMINI_MODEL=gemini-2.5-pro
```

### Alterar o prompt do Gemini

Edite o dicionário `prompt` em `services/gemini_cutter.py`. O prompt atual está em português e define:
- Tipos de momento viral a priorizar
- Formato esperado do JSON de retorno
- Regras de duração (60–120s)

### Adicionar metadados extras aos cortes

1. Adicione campos em `ViralCut` e `CutResult` em `schemas.py`
2. Atualize o prompt no `gemini_cutter.py` para incluir os novos campos
3. Atualize o mapeamento em `_parse_viral_cuts` se necessário
4. Atualize `ffmpeg_cutter.py` se o novo campo afetar o corte

### Mudar formato de saída dos clipes

Edite os argumentos do ffmpeg em `services/ffmpeg_cutter.py`:
```python
cmd = [
    "ffmpeg", "-y",
    "-ss", start_sec,
    "-i", str(input_path),
    "-t", str(cut.duracao),
    "-c:v", "libx264",
    "-c:a", "aac",
    "-vf", "scale=1080:1920",   # ← exemplo: força formato vertical
    str(output_path),
]
```

---

## Fluxo de Dados

```
                  ┌──────────────────┐
                  │  AutoCutVideos   │
                  │  localhost:8080  │
                  └────────┬─────────┘
                           │ GET /api/videos/trending
                           ▼
┌──────────────────────────────────────────┐
│           trending.py                    │
│  GET /trending → proxy                   │
└──────────────────────────────────────────┘

┌──────────────────────────────────────────┐
│           download.py                    │
│  POST /download → yt-dlp → downloads/   │
│  POST /download/batch → batch download  │
└──────────────────────────────────────────┘

┌──────────────────────────────────────────┐
│           cuts.py                        │
│  POST /cuts/suggest → Gemini → ViralCut[]│
│  POST /cut → ffmpeg → clips/            │
└──────────────────────────────────────────┘

┌──────────────────────────────────────────┐
│           pipeline.py                    │
│  POST /pipeline → trending → download   │
│                 → Gemini → ffmpeg       │
└──────────────────────────────────────────┘
```

---

## Tratamento de Erros

| Cenário | Comportamento |
|---|---|
| AutoCutVideos offline | `/download` cai para download direto; `/pipeline` retorna lista vazia |
| Gemini API sem chave | Erro 500 com mensagem clara |
| Vídeo não encontrado no YouTube | yt-dlp retorna erro, propagado como exceção |
| Arquivo de vídeo não existe no cut | HTTP 400: "Call POST /download first" |
| ffmpeg falha | Erro logado, continua com os demais cortes |
| Timestamp inválido no ViralCut | `_ts_to_seconds` lança `ValueError` |
