"""Vigía de noticias bomba: busca en internet noticias de mercado de EE. UU. MUY grandes de las últimas 24-48 h.
Si hay alguna nueva, la guarda en data/alertas.json (pendiente) y escribe `hay=1` en GITHUB_OUTPUT para avisar.

    python3 pipeline/alertas.py
"""
import json, os, sys
from datetime import datetime, timezone
import anthropic
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos import leer, guardar, gasto, ahora, parecido

MODEL = "claude-opus-5-5"
PRECIO_IN, PRECIO_OUT = 4.0, 20.0

UMBRAL = """The channel (Margin Notes, money for a US audience) has these series; "bomb" news can come from ANY of them:
- Why It Moved: a large, well-known US company's stock moving 15%+ in a day or 40%+ in a week; the S&P 500 or Nasdaq
  moving 3%+ in a day; a record or crash; crypto or gold moving 20%+ in days; a giant merger or IPO.
- Paper Trail: a major company, bank, broker, exchange or famous brand going bankrupt, collapsing, being bailed out,
  or a huge court case / SEC action with public filings.
- The Fine Print: a big company changing its terms, fees, contracts or insurance policies in a way that hits millions
  of Americans (bank fees, airline rules, streaming terms, insurers dropping coverage, new BNPL rules...).
- Algorithms Decoded: a change to an algorithm that touches people's money (credit scores like FICO/VantageScore,
  surge pricing, insurance pricing models, AI used for loans or hiring) that is national news.
- Future Patents: a patent or product filing by Apple, Amazon, Google, Tesla, Nvidia, Meta, OpenAI, etc. that
  big outlets are covering.
- Simulated / Run the Numbers: a new official number that changes Americans' money math and is national news
  (Social Security trust fund date or COLA, a surprise Fed decision, inflation or jobs far from expectations,
  record home prices or mortgage rates, a new tax rule).
Only include events that are truly big and national, with a clear money angle. The owner rejected as NOT big enough: "best market week in 19 months (S&P +5.6%)", "a $44B tech merger", "a recent IPO up 11% in a day". The bar is higher than that: think historic, shocking, everyone-is-talking-about-it. If nothing meets this bar, return an
empty list. Do not pad the list."""

SCHEMA = {"type": "object", "properties": {"alertas": {"type": "array", "items": {"type": "object", "properties": {
    "titular": {"type": "string", "description": "headline in Spanish, max 90 chars, with the key number"},
    "que_paso": {"type": "string", "description": "2-3 sentences in Spanish, only facts the sources state, with numbers and date"},
    "por_que_importa": {"type": "string", "description": "1-2 sentences in Spanish: why a US audience will search for this"},
    "idea_video": {"type": "string", "description": "YouTube title in English, under 60 characters"},
    "serie": {"type": "string", "enum": ["Why It Moved", "Paper Trail", "The Fine Print", "Algorithms Decoded", "Future Patents", "Simulated", "Run the Numbers", "Real Life Money"]},
    "fuentes": {"type": "array", "items": {"type": "string"}, "description": "source URLs"},
    "fecha": {"type": "string", "description": "date of the event, YYYY-MM-DD"},
    "intensidad": {"type": "integer", "description": "1-10, how big the news is"}},
    "required": ["titular", "que_paso", "por_que_importa", "idea_video", "serie", "fuentes", "fecha", "intensidad"], "additionalProperties": False}}},
    "required": ["alertas"], "additionalProperties": False}


def salida(k, v):
    p = os.environ.get("GITHUB_OUTPUT")
    if p:
        with open(p, "a") as f: f.write(f"{k}={v}\n")
    print(f"{k}={v}")


def main():
    client = anthropic.Anthropic()
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    msgs = [{"role": "user", "content": f"Today is {hoy}. Search the web for US money news from the last 48 hours across ALL the series below (markets, bankruptcies, fee and contract changes, money algorithms, big-tech patents, new official numbers). Run separate searches per series.\n{UMBRAL}\n"
             "For each qualifying event give the date, the exact numbers, why it happened according to the sources, and the source URLs. "
             "Only state what the sources say."}]
    tools = [{"type": "web_search_20260209", "name": "web_search", "max_uses": 10}]
    tin = tout = 0; texto = ""
    for _ in range(4):
        r = client.beta.messages.create(model=MODEL, max_tokens=16000, betas=["server-side-fallback-2026-07-01"], fallbacks="default",
                                        output_config={"effort": "medium"}, tools=tools, messages=msgs)
        tin += r.usage.input_tokens; tout += r.usage.output_tokens
        if r.stop_reason == "pause_turn":
            msgs.append({"role": "assistant", "content": r.content}); continue
        if r.stop_reason != "refusal": texto = "\n".join(b.text for b in r.content if b.type == "text")
        break
    if not texto.strip():
        gasto("vigía de noticias", (tin * PRECIO_IN + tout * PRECIO_OUT) / 1e6 + .10, tin, tout); salida("hay", "0"); return
    r = client.beta.messages.create(model=MODEL, max_tokens=8000, betas=["server-side-fallback-2026-07-01"], fallbacks="default",
                                    output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
                                    messages=[{"role": "user", "content": f"{UMBRAL}\n\nFrom these search notes, list only the events that meet the bar:\n\n{texto}"}])
    tin += r.usage.input_tokens; tout += r.usage.output_tokens
    gasto("vigía de noticias", (tin * PRECIO_IN + tout * PRECIO_OUT) / 1e6 + .10, tin, tout)
    nuevas = json.loads(next(b.text for b in r.content if b.type == "text"))["alertas"] if r.stop_reason != "refusal" else []

    alertas = leer("alertas.json", []); hechos = leer("videos.json", [])
    añadidas = []
    for a in nuevas:
        if a["intensidad"] < 8: continue
        if any(parecido(a["titular"], x["titular"]) > .4 or parecido(a["idea_video"], x.get("idea_video")) > .5 for x in alertas): continue
        if any(parecido(a["idea_video"], v["titulo"]) > .5 for v in hechos): continue
        a.update({"id": f"alerta-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M')}-{len(añadidas) + 1}", "estado": "pendiente", "detectada": ahora()})
        alertas.append(a); añadidas.append(a)
    guardar("alertas.json", alertas[-200:])
    if añadidas:
        cuerpo = "\n\n".join(f"### 🚨 {a['titular']}\n{a['que_paso']}\n\n**Por qué importa:** {a['por_que_importa']}\n\n"
                             f"**Serie:** {a['serie']} · **Vídeo:** {a['idea_video']}\n\nFuentes: " + " · ".join(a["fuentes"][:3]) for a in añadidas)
        open("alerta_issue.md", "w").write(cuerpo + "\n\nDecide en el panel → pestaña **🚨 Noticias bomba** (Hacer vídeo / No).")
        open("alerta_titulo.txt", "w").write(f"🚨 Noticia bomba: {añadidas[0]['titular']}" + (f" (+{len(añadidas) - 1})" if len(añadidas) > 1 else ""))
    salida("hay", "1" if añadidas else "0")


if __name__ == "__main__":
    main()
