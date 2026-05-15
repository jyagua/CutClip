import json
from google import genai
from google.genai import types
from config import settings
from schemas import ViralCut

client = genai.Client(api_key=settings.gemini_api_key)


def _normalize(item: dict) -> dict:
    out = {}

    for raw_key, v in item.items():
        key = raw_key.lower().strip().replace("*", "").replace(" ", "_").replace("(", "").replace(")", "")

        if key in ("titulo_sugerido", "titulo", "title", "título_sugerido", "título", "título_sugerido"):
            out["titulo_sugerido"] = v

        elif key in ("start", "inicio", "início", "timestamp_inicio", "timestamp_início"):
            out["start"] = v

        elif key in ("end", "fim", "timestamp_fim"):
            out["end"] = v

        elif key == "timestamp_inicio_fim" or "timestamp" in key or "inicio" in key or "fim" in key:
            combined = str(v).replace("\u2192", "-").replace("\u2013", "-").replace("\u2014", "-")
            parts = combined.split("-")
            if len(parts) >= 2:
                out["start"] = parts[0].strip()
                out["end"] = parts[1].strip()
            elif len(parts) == 1:
                out["start"] = parts[0].strip()

        elif key in ("duracao", "duração", "duration", "duracao_segundos", "duração_em_segundos", "duracao_s"):
            out["duracao"] = int(v) if not isinstance(v, int) else v

        elif key in ("por_que_e_viral", "porque_e_viral", "por_quê_e_viral", "motivo", "reason", "explicacao", "por_que_é_viral", "justificativa"):
            out["por_que_e_viral"] = v

        elif any(x in key for x in ("legenda", "caption", "sugestao")):
            out["legenda"] = v

        elif key in ("plataforma_ideal", "plataforma", "platform", "plataforma_recomendada"):
            out["plataforma_ideal"] = v

    return out


def _parse_viral_cuts(text: str) -> list[ViralCut]:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        text = text.rsplit("\n", 1)[0]
        if text.endswith("```"):
            text = text[:-3]

    data = json.loads(text)
    if isinstance(data, dict) and "cuts" in data:
        data = data["cuts"]

    normalized = [_normalize(c) for c in data]

    return [ViralCut(**n) for n in normalized]


def suggest_cuts(video_urls: list[str], num_cuts: int = 5) -> list[ViralCut]:
    links_section = "\n".join(video_urls)
    n = len(video_urls)

    prompt = (
        "Você é um editor de vídeo especializado em criar cortes virais para o YouTube.\n"
        "\n"
        f"Vou te fornecer {n} link(s) de vídeo do YouTube. Para cada vídeo:\n"
        "\n"
        "1. Analise o conteúdo completo do vídeo.\n"
        f"2. Identifique entre 1 e {num_cuts} momentos com maior potencial viral, priorizando:\n"
        "   - Frases de impacto, insights surpreendentes ou revelações\n"
        "   - Momentos de humor, tensão ou emoção forte\n"
        "   - Argumentos polêmicos ou contraintuitivos\n"
        "   - Ganchos que gerem curiosidade imediata\n"
        "\n"
        "Para cada corte identificado, entregue:\n"
        "\n"
        "• **Título sugerido** (máx. 60 caracteres, estilo clickbait honesto)\n"
        "• **Timestamp de início e fim** (ex: 04:32 → 07:15)\n"
        "• **Duração** (em segundos)\n"
        "• **Por que é viral** (1-2 frases explicando o potencial)\n"
        "• **Sugestão de legenda/caption** para redes sociais\n"
        "• **Plataforma ideal** (YouTube Shorts, TikTok, Instagram Reels, ou todas)\n"
        "\n"
        "Links dos vídeos:\n"
        f"{links_section}\n"
        "\n"
        f"Quantidade de cortes desejada: {num_cuts} por vídeo\n"
        "\n"
        "Idioma dos cortes: mesmo do vídeo\n"
        "\n"
        "Priorizar: engajamento geral, polêmico"
    )

    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        ),
    )

    return _parse_viral_cuts(response.text)
