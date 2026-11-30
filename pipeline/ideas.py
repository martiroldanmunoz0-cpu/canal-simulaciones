"""Claude propone ideas nuevas para el canal, sin repetir nada de lo hecho.

    python3 pipeline/ideas.py --cantidad 5 [--tema "..."] [--serie "..."]
"""
import argparse, json, os, sys
from datetime import datetime, timezone
import anthropic
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos import ROOT, leer, guardar, repeticiones, gasto, ahora

MODEL = "claude-opus-5-5"
PRECIO_IN, PRECIO_OUT = 4.0, 20.0  # $ por millón de tokens (Claude Opus 5.5)

SCHEMA = {
    "type": "object",
    "properties": {"ideas": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "titulo": {"type": "string", "description": "YouTube title in English, under 60 characters"},
            "serie": {"type": "string"},
            "tema": {"type": "string", "description": "short kebab-case topic key, unique per subject"},
            "gancho": {"type": "string", "description": "first spoken line of the video, in English"},
            "datos": {"type": "string", "description": "real public datasets or documents the video will use"},
            "por_que": {"type": "string", "description": "in Spanish: why this can perform with a US audience"},
        },
        "required": ["titulo", "serie", "tema", "gancho", "datos", "por_que"],
        "additionalProperties": False}}},
    "required": ["ideas"],
    "additionalProperties": False,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cantidad", type=int, default=5)
    ap.add_argument("--tema", default="")
    ap.add_argument("--serie", default="")
    a = ap.parse_args()

    hechos = [f"- {v['titulo']} [{v.get('tema','')}] ({v.get('estado')})" for v in leer("videos.json", [])]
    canal = [f"- {c['titulo']}" for c in leer("canal.json", {}).get("videos", [])]
    propuestas = [f"- {i['titulo']} [{i.get('tema','')}]" for i in leer("ideas.json", []) if i.get("estado") == "propuesta"]
    descartes = [f"- {v['titulo']}: {v.get('motivo','')}" for v in leer("videos.json", []) if v.get("estado") == "descartado" and v.get("motivo")]
    formatos = open(os.path.join(ROOT, "contexto", "formatos.md"), encoding="utf-8").read()

    system = ("You develop video ideas for Margin Notes, a faceless YouTube channel for a US audience about money. "
              "Every video answers one money question with real public data or real documents and original computation "
              "(simulations, optimization, reading contracts or court filings). Never propose a topic the channel already covered, "
              "and never invent statistics: name the real data source the video would use.")
    user = f"""Channel series and example ideas:
{formatos}

Already made, scheduled or in production (do NOT repeat these topics):
{chr(10).join(hechos) or '- none'}

Already on the YouTube channel:
{chr(10).join(canal) or '- none'}

Ideas already proposed and waiting (do not repeat):
{chr(10).join(propuestas) or '- none'}

What the owner disliked before:
{chr(10).join(descartes) or '- nothing yet'}

Propose {a.cantidad} new video ideas.{f' Topic focus: {a.tema}.' if a.tema else ''}{f' Series: {a.serie}.' if a.serie else ' Mix the series.'}
Each must be a distinct subject, strong for a US audience, high-RPM (money, insurance, taxes, housing, debt, business) and doable with free public data."""

    client = anthropic.Anthropic()
    r = client.beta.messages.create(
        model=MODEL, max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        output_config={"effort": "high", "format": {"type": "json_schema", "schema": SCHEMA}},
        system=system, messages=[{"role": "user", "content": user}],
    )
    u = r.usage
    gasto("ideas", (u.input_tokens * PRECIO_IN + u.output_tokens * PRECIO_OUT) / 1e6, u.input_tokens, u.output_tokens)
    if r.stop_reason == "refusal":
        sys.exit("Claude no pudo proponer ideas (refusal).")
    texto = next(b.text for b in r.content if b.type == "text")
    nuevas = json.loads(texto)["ideas"]

    ideas = leer("ideas.json", [])
    sello = datetime.now(timezone.utc).strftime("%Y%m%d%H%M")
    for n, i in enumerate(nuevas, 1):
        rep = repeticiones(i["titulo"], i["tema"])
        rep += [f'"{x["titulo"]}" (ya propuesta)' for x in ideas if x.get("estado") == "propuesta" and x.get("tema") == i["tema"]]
        ideas.append({**i, "id": f"idea-{sello}-{n}", "estado": "propuesta", "repetida": bool(rep), "parecida_a": rep, "creada": ahora()})
    guardar("ideas.json", ideas)
    print(f"{len(nuevas)} ideas nuevas")


if __name__ == "__main__":
    main()
