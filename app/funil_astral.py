"""Funil de venda do Astral (spec 106): quiz → prévia grátis → PDF personalizado pago → guia no WhatsApp (bump mensal).

Portas (cada criativo leva a uma): /q/numerologia, /q/mapa, /q/ano-2027, /q/casal.
Os cálculos são do app/astro.py; os textos fixos de app/textos_astrais.py; a IA (Hermes) escreve só a carta pessoal.
O PDF é HTML + CSS renderizado pelo WeasyPrint (fontes OFL em app/fontes).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import logging
import math
import random
import time
from pathlib import Path

from produtos_core import ia_zap
from produtos_core.funil import Cakto, Funil, FunilErro, Oferta, registrar

from app import astro
from app.textos_astrais import ANO, CASA, COMBINADOS, COMBINA_ELEM, RITUAL_ANO, ELEM_TXT, MES_PESSOAL, MESES, NUM, PLANETA, POSICAO, SIGNO

log = logging.getLogger("astralai.funil")
RAIZ = Path(__file__).resolve().parent.parent
FONTES = Path(__file__).resolve().parent / "fontes"
PRINCIPAL = {"numerologia": "numerologia", "mapa": "mapa", "ano-2027": "ano2027", "casal": "casal"}
TITULO_DOC = {"numerologia": "Mapa Numerológico Completo", "mapa": "Mapa Astral Completo", "ano2027": "Seu 2027 Mês a Mês",
              "casal": "Compatibilidade do Casal"}
ANO_ALVO = 2027
e = html.escape


# ------------------------------------------------------------------------------------------- leitura do lead
def _data(v, campo="data de nascimento") -> dt.date:
    try:
        d = dt.date.fromisoformat(str(v)[:10])
    except ValueError:
        raise FunilErro(f"Confere a {campo}.")
    if not (1900 <= d.year <= dt.date.today().year):
        raise FunilErro(f"Confere a {campo}.")
    return d


def _nome(v, campo="nome completo") -> str:
    n = " ".join(str(v or "").split())[:120]
    if len(n.split()) < 2 or len(astro._limpo(n)) < 4:
        raise FunilErro(f"Escreve o {campo} (nome e sobrenome).")
    return n


def _pessoa(lead: dict, suf: str = "") -> dict:
    r = lead["respostas"]
    nome = _nome(r.get("nome" + suf) or (lead["dados"].get("nome") if not suf else ""))
    nasc = _data(r.get("nascimento" + suf))
    return {"nome": nome, "primeiro": nome.split()[0].title(), "nasc": nasc, "num": astro.numerologia(nome, nasc),
            "sol": astro.signo_de(_sol_aprox(nasc))["signo"]}


def _sol_aprox(d: dt.date) -> float:
    """Longitude do Sol ao meio-dia UTC (para o signo solar sem pedir hora)."""
    return astro.mapa(dt.datetime(d.year, d.month, d.day, 12, tzinfo=dt.timezone.utc), 0, 0)["planetas"]["Sol"]["longitude"]


def ano_pessoal(nasc: dt.date, ano: int = ANO_ALVO) -> int:
    return astro.reduzir(sum(int(c) for c in f"{nasc:%d%m}{ano}"))


def meses_pessoais(ap: int) -> list[int]:
    base = {11: 2, 22: 4, 33: 6}.get(ap, ap)
    return [((base + m - 1) % 9) + 1 for m in range(1, 13)]


def _mapa_completo(lead: dict) -> dict:
    r = lead["respostas"]
    cid = str(r.get("cidade") or "").strip()
    if len(cid) < 3:
        raise FunilErro("Escreve a cidade onde você nasceu.")
    try:
        g = astro.geocodificar(cid)
    except ValueError as ex:
        raise FunilErro(str(ex))
    hora_txt = str(r.get("hora") or "").strip()
    sem_hora = not hora_txt
    try:
        hora = dt.time.fromisoformat(hora_txt[:5]) if hora_txt else dt.time(12, 0)
    except ValueError:
        raise FunilErro("Confere a hora de nascimento (ex.: 14:30).")
    nasc = _data(r.get("nascimento"))
    m = astro.mapa(astro.para_utc(nasc, hora, g["fuso"]), g["lat"], g["lon"])
    return {"mapa": m, "local": g, "sem_hora": sem_hora, "hora": hora_txt}


# ------------------------------------------------------------------------------------------- prévia (grátis)
def previa(lead: dict) -> dict:
    porta = lead["porta"]
    p = _pessoa(lead)
    n = p["num"]
    if porta == "numerologia":
        d = NUM[n["destino"]]
        return {"titulo": f"{p['primeiro']}, o seu número é {n['destino']}",
                "subtitulo": f"{d['arquetipo']}: {d['chave']}",
                "destaques": [{"rotulo": "Destino", "valor": str(n["destino"])}, {"rotulo": "Expressão", "valor": str(n["expressao"])},
                              {"rotulo": "Alma", "valor": "?"}, {"rotulo": f"Ano {ANO_ALVO}", "valor": "?"}],
                "texto": f"{n['significados']['destino']}\nSua maior força: {d['luz'][0].lower()}. "
                         f"E o ponto que mais trava a sua vida hoje começa com \"{d['sombra'][0].split()[0].lower()}…\"",
                "bloqueado": [{"titulo": "Número da Alma: o que o seu coração quer"}, {"titulo": "Amor, dinheiro e carreira pelo seu número"},
                              {"titulo": f"Seu {ANO_ALVO}: o ano pessoal {ano_pessoal(p['nasc'])} mês a mês"},
                              {"titulo": "Carta pessoal escrita para você"}]}
    if porta == "mapa":
        mc = _mapa_completo(lead)
        pl = mc["mapa"]["planetas"]
        asc = "?" if mc["sem_hora"] else mc["mapa"]["ascendente"]["signo"]
        return {"titulo": f"{p['primeiro']}, Sol em {pl['Sol']['signo']} e Lua em {pl['Lua']['signo']}",
                "subtitulo": f"Nascida(o) em {mc['local']['cidade']}" + ("" if mc["sem_hora"] else f", ascendente em {asc}"),
                "destaques": [{"rotulo": "Sol", "valor": pl["Sol"]["signo"]}, {"rotulo": "Lua", "valor": pl["Lua"]["signo"]},
                              {"rotulo": "Ascendente", "valor": asc}, {"rotulo": "Vênus", "valor": "?"}],
                "texto": f"Sol em {pl['Sol']['signo']}: {SIGNO[pl['Sol']['signo']]['essencia']}.\n"
                         f"Lua em {pl['Lua']['signo']}: você sente {SIGNO[pl['Lua']['signo']]['estilo']}.",
                "bloqueado": [{"titulo": "Vênus e Marte: como você ama e deseja"}, {"titulo": "As 12 casas: dinheiro, carreira, família"},
                              {"titulo": "Roda do seu céu desenhada com os 10 planetas"}, {"titulo": "Carta pessoal escrita para você"}]}
    if porta == "ano-2027":
        ap = ano_pessoal(p["nasc"])
        tema, faz, _ = ANO[ap]
        ms = meses_pessoais(ap)
        melhor = MESES[ms.index(8)] if 8 in ms else MESES[0]
        return {"titulo": f"{p['primeiro']}, {ANO_ALVO} é o seu {tema.lower()}",
                "subtitulo": f"Ano pessoal {ap}",
                "destaques": [{"rotulo": "Ano pessoal", "valor": str(ap)}, {"rotulo": "Mês do dinheiro", "valor": melhor},
                              {"rotulo": "Mês do amor", "valor": "?"}, {"rotulo": "Mês de cuidado", "valor": "?"}],
                "texto": faz,
                "bloqueado": [{"titulo": "Os 12 meses de 2027, um por um"}, {"titulo": "O que evitar e quando"},
                              {"titulo": "Datas para amor, dinheiro e mudanças"}, {"titulo": "Carta pessoal escrita para você"}]}
    if porta == "casal":
        q = _pessoa(lead, "2")
        nota, leitura = _compat(p, q)
        return {"titulo": f"{p['primeiro']} e {q['primeiro']}: {nota}% de sintonia",
                "subtitulo": f"{p['sol']} com {q['sol']} · destinos {p['num']['destino']} e {q['num']['destino']}",
                "destaques": [{"rotulo": "Sintonia", "valor": f"{nota}%"}, {"rotulo": "Elementos", "valor": f"{astro.ELEMENTO[p['sol']][:4]}+{astro.ELEMENTO[q['sol']][:4]}"},
                              {"rotulo": "Ponto forte", "valor": "?"}, {"rotulo": "Ponto de atrito", "valor": "?"}],
                "texto": leitura,
                "bloqueado": [{"titulo": "Onde vocês se completam"}, {"titulo": "O que causa as brigas (e como evitar)"},
                              {"titulo": f"O casal em {ANO_ALVO}"}, {"titulo": "Carta para o casal"}]}
    raise FunilErro("Página não encontrada.", 404)


def _compat(p: dict, q: dict) -> tuple[int, str]:
    ea, eb = astro.ELEMENTO[p["sol"]], astro.ELEMENTO[q["sol"]]
    nota, leitura = COMBINA_ELEM[frozenset([ea, eb])]
    da, db = p["num"]["destino"], q["num"]["destino"]
    ajuste = 4 if da == db else (3 if (da + db) % 2 == 0 else -2)
    return max(55, min(97, nota + ajuste)), leitura


# ------------------------------------------------------------------------------------------- PDF
CSS = """
@font-face { font-family: 'Cormorant'; src: url('{fontes}/CormorantGaramond.ttf'); font-weight: 300 700; }
@font-face { font-family: 'Cormorant'; src: url('{fontes}/CormorantGaramond-Italic.ttf'); font-style: italic; font-weight: 300 700; }
@font-face { font-family: 'Inter'; src: url('{fontes}/Inter.ttf'); font-weight: 100 900; }
@page { size: A4; margin: 22mm 20mm 20mm; background: #fbf8f2;
  @bottom-center { content: "{marca} · " counter(page); font: 8pt 'Inter'; color: #9a8f7c; } }
@page capa { margin: 0; background: #0e0b1f; @bottom-center { content: none; } }
* { box-sizing: border-box; font-variant-numeric: lining-nums; }
body { font-family: 'Inter'; font-size: 10.2pt; line-height: 1.6; color: #241e33; }
h1, h2, h3, .serif { font-family: 'Cormorant'; font-weight: 600; color: #1b1530; }
h2 { font-size: 26pt; line-height: 1.1; margin: 0 0 4mm; }
h3 { font-size: 15pt; margin: 6mm 0 2mm; }
.kicker { font: 600 7.5pt 'Inter'; letter-spacing: 2.4pt; text-transform: uppercase; color: #a8853f; margin: 0 0 2mm; }
.capa { page: capa; height: 297mm; position: relative; color: #f4ead6; overflow: hidden; }
.capa svg.ceu { position: absolute; inset: 0; }
.capa .meio { position: absolute; left: 22mm; right: 22mm; top: 92mm; text-align: center; }
.capa .marca { font: 600 8pt 'Inter'; letter-spacing: 5pt; text-transform: uppercase; color: #d4b06a; }
.capa h1 { color: #f6ecd8; font-size: 40pt; line-height: 1.02; margin: 7mm 0 5mm; font-weight: 500; }
.capa .para { font: italic 400 17pt 'Cormorant'; color: #d9c8a4; }
.capa .rodape { position: absolute; bottom: 20mm; left: 0; right: 0; text-align: center; font: 8pt 'Inter'; color: #8d82a8; letter-spacing: 1pt; }
.capa .selo { display: inline-block; margin-top: 10mm; border: .6pt solid #d4b06a; border-radius: 30mm; padding: 2.4mm 7mm; font: 600 8pt 'Inter'; letter-spacing: 2pt; color: #d4b06a; }
.quebra { break-before: page; }
.intro { font: italic 400 14pt 'Cormorant'; color: #4b4160; margin: 0 0 6mm; }
.bloco { margin-bottom: 9mm; }
.numgrande { display: flex; gap: 7mm; align-items: center; margin: 4mm 0 5mm; padding: 6mm; border-radius: 5mm; background: #fff; border: .5pt solid #eadfc8; }
.numgrande .n { flex: 0 0 30mm; height: 30mm; border-radius: 15mm; background: #1b1530; color: #e9cf95; font: 300 34pt 'Inter'; text-align: center; line-height: 30mm; }
.numgrande .t b { display: block; font: 600 16pt 'Cormorant'; color: #1b1530; }
.numgrande .t span { color: #6b6280; font-size: 9pt; }
.duas { display: flex; gap: 5mm; }
.duas > div { flex: 1; background: #fff; border: .5pt solid #eadfc8; border-radius: 4mm; padding: 4.5mm 5mm; }
.duas h4 { margin: 0 0 1.5mm; font: 600 7.5pt 'Inter'; letter-spacing: 1.6pt; text-transform: uppercase; color: #a8853f; }
ul { margin: 0; padding-left: 4.5mm; } li { margin: .6mm 0; }
.faixa { margin: 5mm 0; padding: 5mm 6mm; border-radius: 4mm; background: #1b1530; color: #efe4cc; }
.faixa b { color: #e9cf95; font-family: 'Cormorant'; font-size: 13pt; }
.carta { font: 400 12.4pt/1.55 'Cormorant'; color: #2a2340; }
.carta p { margin: 0 0 3.2mm; }
.assin { font: italic 500 15pt 'Cormorant'; color: #a8853f; margin-top: 5mm; }
table.tab { width: 100%; border-collapse: collapse; font-size: 9.4pt; }
table.tab td, table.tab th { padding: 1.7mm 2.4mm; border-bottom: .5pt solid #eadfc8; vertical-align: top; text-align: left; }
table.tab th { font: 600 7.2pt 'Inter'; letter-spacing: 1.2pt; text-transform: uppercase; color: #a8853f; }
table.tab td.m { width: 24mm; font: 600 12pt 'Cormorant'; color: #1b1530; }
table.tab td.k { width: 10mm; text-align: center; font: 600 11pt 'Inter'; color: #a8853f; }
.roda { text-align: center; margin: 2mm 0 4mm; }
.mini { color: #7b7290; font-size: 8.4pt; }
.grade4 { display: flex; flex-wrap: wrap; gap: 3.5mm; margin: 3mm 0 5mm; }
.grade4 > div { flex: 1 1 22mm; background: #fff; border: .5pt solid #eadfc8; border-radius: 4mm; padding: 3.5mm 4mm; }
.grade4 b { display: block; font: 400 17pt 'Inter'; color: #1b1530; line-height: 1.1; }
.grade4 span { font: 600 7pt 'Inter'; letter-spacing: 1.4pt; text-transform: uppercase; color: #a8853f; }
.fim { text-align: center; margin-top: 12mm; color: #6b6280; }
.fim b { font: 600 16pt 'Cormorant'; color: #1b1530; display: block; margin-bottom: 2mm; }
"""

GLIFO_SIGNO = "♈♉♊♋♌♍♎♏♐♑♒♓"
GLIFO_PLANETA = {"Sol": "☉", "Lua": "☽", "Mercúrio": "☿", "Vênus": "♀", "Marte": "♂", "Júpiter": "♃", "Saturno": "♄",
                 "Urano": "♅", "Netuno": "♆", "Plutão": "♇"}


def _ceu_svg(semente: str) -> str:
    rnd = random.Random(semente)
    pontos = "".join(f'<circle cx="{rnd.uniform(0, 210):.1f}" cy="{rnd.uniform(0, 297):.1f}" r="{rnd.choice([.18, .25, .3, .45, .6]):.2f}" '
                     f'fill="#f4e6c4" opacity="{rnd.uniform(.25, .95):.2f}"/>' for _ in range(260))
    return (f'<svg class="ceu" width="210mm" height="297mm" viewBox="0 0 210 297" xmlns="http://www.w3.org/2000/svg">'
            f'<defs><radialGradient id="g" cx="50%" cy="38%" r="70%"><stop offset="0" stop-color="#2b2152"/><stop offset=".55" stop-color="#151033"/>'
            f'<stop offset="1" stop-color="#0b0918"/></radialGradient></defs><rect width="210" height="297" fill="url(#g)"/>{pontos}'
            f'<circle cx="105" cy="128" r="62" fill="none" stroke="#d4b06a" stroke-opacity=".35" stroke-width=".3"/>'
            f'<circle cx="105" cy="128" r="70" fill="none" stroke="#d4b06a" stroke-opacity=".18" stroke-width=".25"/></svg>')


def _roda_svg(m: dict) -> str:
    """Roda do mapa: 12 signos a partir do ascendente à esquerda, planetas pela longitude."""
    asc = m["ascendente"]["longitude"]
    cx = cy = 80
    def pt(lon, r):
        a = math.radians(180 + (lon - asc))
        return cx + r * math.cos(a), cy - r * math.sin(a)
    s = [f'<svg width="112mm" height="112mm" viewBox="0 0 160 160" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans">',
         '<circle cx="80" cy="80" r="78" fill="#1b1530"/><circle cx="80" cy="80" r="64" fill="#231b40"/>',
         '<circle cx="80" cy="80" r="40" fill="#fbf8f2" fill-opacity=".04" stroke="#d4b06a" stroke-opacity=".5" stroke-width=".3"/>']
    for i in range(12):
        x1, y1 = pt(i * 30, 64); x2, y2 = pt(i * 30, 78)
        s.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#d4b06a" stroke-width=".35"/>')
        gx, gy = pt(i * 30 + 15, 71)
        s.append(f'<text x="{gx:.2f}" y="{gy + 2.2:.2f}" font-size="6.4" text-anchor="middle" fill="#e9cf95">{GLIFO_SIGNO[i]}</text>')
    usados: list[tuple[float, float]] = []
    for nome, p in m["planetas"].items():
        lon = p["longitude"]
        r = 54
        while any(abs(((lon - u + 180) % 360) - 180) < 7 and abs(r - ru) < 6 for u, ru in usados):
            r -= 7
        usados.append((lon, r))
        x, y = pt(lon, r); lx, ly = pt(lon, 63.5)
        s.append(f'<line x1="{lx:.2f}" y1="{ly:.2f}" x2="{x:.2f}" y2="{y:.2f}" stroke="#d4b06a" stroke-opacity=".35" stroke-width=".25"/>')
        s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.6" fill="#fbf8f2"/>')
        s.append(f'<text x="{x:.2f}" y="{y + 1.9:.2f}" font-size="5" text-anchor="middle" fill="#1b1530">{GLIFO_PLANETA[nome]}</text>')
    ax, ay = pt(asc, 82)
    s.append(f'<text x="{ax - 1:.2f}" y="{ay + 1.5:.2f}" font-size="3.6" text-anchor="end" fill="#a8853f" font-family="Inter">ASC</text>')
    s.append("</svg>")
    return "".join(s)


def _capa(titulo: str, para: str, marca: str, semente: str, selo: str) -> str:
    return (f'<section class="capa">{_ceu_svg(semente)}<div class="meio"><div class="marca">{e(marca)}</div>'
            f'<h1>{e(titulo)}</h1><div class="para">preparado para {e(para)}</div><div class="selo">{e(selo)}</div></div>'
            f'<div class="rodape">Material pessoal e intransferível · gerado em {dt.date.today():%d/%m/%Y}</div></section>')


def _paragrafos(txt: str) -> str:
    return "".join(f"<p>{e(t.strip())}</p>" for t in txt.split("\n") if t.strip())


PRATICA = {
    "destino": lambda d: f"Na sua estrada vão aparecer, de novo e de novo, situações que pedem {d['chave']}. Quando você foge disso, a vida "
                         f"trava; quando aceita, as portas abrem. {d['conselho']}",
    "expressao": lambda d: f"É o que você faz bem sem esforço e o que as pessoas procuram em você. No trabalho, isso aparece assim: {d['trabalho']}",
    "alma": lambda d: f"É o desejo que fala mais alto quando ninguém está olhando. No amor, ele pede isto: {d['amor']}",
    "personalidade": lambda d: f"Antes de te conhecerem, as pessoas te leem como alguém de {d['chave']}. Use isso a seu favor na primeira "
                               f"conversa, na entrevista e no primeiro encontro.",
}


def _bloco_numero(chave: str, n: int, p: dict) -> str:
    nome, sub, expl = POSICAO[chave]
    d = NUM[n]
    return (f'<div class="bloco"><p class="kicker">{e(nome)} · {e(sub)}</p><div class="numgrande"><div class="n">{n}</div><div class="t"><b>{e(d["arquetipo"])}</b>'
            f'<span>{e(expl)}</span></div></div><p><b>{e(astro.SIGNIFICADO.get(n, ""))}</b> {e(PRATICA[chave](d))}</p>'
            f'<div class="duas"><div><h4>Sua luz</h4><ul>{"".join(f"<li>{e(x)}</li>" for x in d["luz"])}</ul></div>'
            f'<div><h4>Sua sombra</h4><ul>{"".join(f"<li>{e(x)}</li>" for x in d["sombra"])}</ul></div></div></div>')


def _doc_numerologia(p: dict, carta: str) -> str:
    n = p["num"]; d = NUM[n["destino"]]
    partes = [f'<section class="quebra"><p class="kicker">Seus números</p><h2>{e(p["primeiro"])}, este é o seu mapa</h2>'
              f'<p class="intro">Cada letra do seu nome e cada número da sua data guardam uma vibração. Juntos, contam quem você é, '
              f'o que veio viver e o que o seu coração procura.</p><div class="grade4">'
              + "".join(f'<div><span>{e(POSICAO[k][0].replace("Número de ", "").replace("Número da ", ""))}</span><b>{n[k]}</b></div>'
                        for k in ("destino", "expressao", "alma", "personalidade"))
              + f'<div><span>Ano {ANO_ALVO}</span><b>{ano_pessoal(p["nasc"])}</b></div></div>'
              f'<div class="faixa"><b>Palavras-chave do seu destino:</b> {e(d["chave"])}. Cor de sorte: {e(d["cor"])}. Dia forte: {e(d["dia"])}.</div>'
              f'{_bloco_numero("destino", n["destino"], p)}</section>']
    partes.append(f'<section class="quebra">{_bloco_numero("expressao", n["expressao"], p)}{_bloco_numero("alma", n["alma"], p)}</section>')
    ap = ano_pessoal(p["nasc"])
    partes.append(f'<section class="quebra">{_bloco_numero("personalidade", n["personalidade"], p)}<div class="bloco"><p class="kicker">Seu ano de {ANO_ALVO}</p>'
                  f'<div class="numgrande"><div class="n">{ap}</div><div class="t"><b>{e(ANO[ap][0])}</b><span>Soma do seu dia e mês de nascimento com {ANO_ALVO}.</span>'
                  f'</div></div><p>{e(ANO[ap][1])} <b>Cuidado:</b> {e(ANO[ap][2])}</p></div></section>')
    da = NUM[n["alma"]]
    partes.append(f'<section class="quebra"><p class="kicker">Vida prática</p><h2>Amor, dinheiro e propósito</h2>'
                  f'<h3>No amor</h3><p>{e(d["amor"])}</p><p>Seu número da Alma ({n["alma"]}) completa: {e(da["amor"])}</p>'
                  f'<h3>No trabalho e no dinheiro</h3><p>{e(d["trabalho"])}</p><p>Seus talentos de Expressão ({n["expressao"]}) apontam para: '
                  f'{e(NUM[n["expressao"]]["trabalho"])}</p><h3>O conselho do seu número</h3><div class="faixa">{e(d["conselho"])}</div></section>')
    partes.append(_secao_carta(p, carta))
    return "".join(partes)


def _doc_ano(p: dict, carta: str | None) -> str:
    ap = ano_pessoal(p["nasc"]); tema, faz, cuidado = ANO[ap]
    ms = meses_pessoais(ap)
    linhas = "".join(f'<tr><td class="m">{MESES[i]}</td><td class="k">{v}</td><td>{e(MES_PESSOAL[v])}</td></tr>' for i, v in enumerate(ms))
    destaque = {8: "dinheiro", 6: "amor e família", 1: "começar algo", 5: "mudanças", 7: "descansar e estudar"}
    dicas = "".join(f'<div><span>{e(r)}</span><b>{e(MESES[ms.index(k)])}</b></div>' for k, r in destaque.items() if k in ms)
    return (f'<section class="quebra"><p class="kicker">Seu {ANO_ALVO}</p><h2>Ano pessoal {ap}: {e(tema.lower())}</h2>'
            f'<p class="intro">O ano pessoal é a soma do seu dia e mês de nascimento com o ano que começa. Ele dá o tom dos 12 meses.</p>'
            f'<div class="duas"><div><h4>O que fazer</h4><p>{e(faz)}</p></div><div><h4>Cuidado com</h4><p>{e(cuidado)}</p></div></div>'
            f'<h3>Os meses mais fortes</h3><div class="grade4">{dicas}</div>'
            f'</section><section class="quebra"><p class="kicker">Mês a mês</p><h2>Os 12 meses do seu ano</h2>'
            f'<table class="tab"><tr><th>Mês</th><th>Nº</th><th>O que pede</th></tr>{linhas}</table></section>'
            f'<section class="quebra"><p class="kicker">Por fases</p><h2>Como aproveitar cada trimestre</h2>{_trimestres(ms)}'
            f'<h3>Ritual de virada para o ano {ap}</h3><div class="faixa"><b>“{e(RITUAL_ANO[ap][0])}”</b><br>{e(RITUAL_ANO[ap][1])}</div></section>'
            + (_secao_carta(p, carta) if carta else ""))


def _trimestres(ms: list[int]) -> str:
    nomes = ["Janeiro a março", "Abril a junho", "Julho a setembro", "Outubro a dezembro"]
    out = []
    for t in range(4):
        tri = ms[t * 3:t * 3 + 3]
        forte = max(set(tri), key=lambda v: {8: 5, 1: 4, 6: 3, 5: 3, 3: 2}.get(v, 1))
        out.append(f'<h3>{nomes[t]}</h3><p>Os meses pessoais {", ".join(str(v) for v in tri)} pedem: '
                   f'{e("; ".join(MES_PESSOAL[v].split(":")[0].lower() for v in tri))}. O mês-chave do trimestre é '
                   f'<b>{MESES[t * 3 + tri.index(forte)]}</b>: {e(MES_PESSOAL[forte].split(": ", 1)[1])}</p>')
    return "".join(out)


def _doc_mapa(p: dict, mc: dict, carta: str) -> str:
    m = mc["mapa"]; pl = m["planetas"]
    asc = m["ascendente"]["signo"]
    linhas = "".join(f'<tr><td class="m">{GLIFO_PLANETA[k]} {e(k)}</td><td>{e(v["signo"])} {v["grau"]:.0f}°</td>'
                     f'<td>{"" if mc["sem_hora"] else "Casa " + str(v["casa"])}</td></tr>' for k, v in pl.items())
    elem = sorted(m["elementos"].items(), key=lambda x: -x[1])
    partes = [f'<section class="quebra"><p class="kicker">O céu do seu nascimento</p><h2>Seu mapa, {e(p["primeiro"])}</h2>'
              f'<p class="mini">{p["nasc"]:%d/%m/%Y}{"" if mc["sem_hora"] else " às " + e(mc["hora"])} · {e(mc["local"]["cidade"])}'
              f'{", " + e(mc["local"]["estado"]) if mc["local"]["estado"] else ""}'
              f'{" · sem hora de nascimento: ascendente e casas não entram" if mc["sem_hora"] else ""}</p>'
              f'<div class="roda">{_roda_svg(m)}</div><table class="tab"><tr><th>Planeta</th><th>Signo</th><th>Casa</th></tr>{linhas}</table></section>',
              f'<section class="quebra"><p class="kicker">Os três pilares</p><h2>Sol, Lua{"" if mc["sem_hora"] else " e Ascendente"}</h2>'
              + _planeta("Sol", pl["Sol"], mc) + _planeta("Lua", pl["Lua"], mc)
              + ("" if mc["sem_hora"] else f'<h3>Ascendente em {e(asc)}</h3><p>É a sua porta de entrada: a primeira impressão que você causa e o jeito de '
                 f'começar as coisas. Com ascendente em {e(asc)}, você chega {e(SIGNO[asc]["estilo"])}.</p>')
              + f'<div class="faixa"><b>Elemento que domina:</b> {e(ELEM_TXT[elem[0][0]])}'
              + (f' Em falta: {e(", ".join(k for k in ("fogo", "terra", "ar", "água") if k not in m["elementos"]))}.' if len(elem) < 4 else "")
              + "</div></section>",
              '<section class="quebra"><p class="kicker">Amor, mente e ação</p><h2>Como você ama, pensa e luta</h2>'
              + "".join(_planeta(k, pl[k], mc) for k in ("Vênus", "Marte", "Mercúrio")) + "</section>",
              '<section class="quebra"><p class="kicker">Sorte e lições</p><h2>Onde a vida expande e onde cobra</h2>'
              + "".join(_planeta(k, pl[k], mc) for k in ("Júpiter", "Saturno"))
              + '<h3>Planetas de geração</h3>' + "".join(f'<p><b>{GLIFO_PLANETA[k]} {e(k)} em {e(pl[k]["signo"])}:</b> {e(PLANETA[k][1])}</p>'
                                                          for k in ("Urano", "Netuno", "Plutão")) + "</section>"]
    partes.append(_secao_carta(p, carta))
    return "".join(partes)


def _planeta(nome: str, v: dict, mc: dict) -> str:
    s = SIGNO[v["signo"]]
    casa = "" if mc["sem_hora"] else f' Ele está na casa {v["casa"]}, a casa de {CASA[v["casa"]]}: é ali que esse tema mais aparece na sua vida.'
    return (f'<h3>{GLIFO_PLANETA[nome]} {e(nome)} em {e(v["signo"])}</h3><p><b>{e(PLANETA[nome][0].capitalize())}.</b> {e(PLANETA[nome][1])} '
            f'Em {e(v["signo"])}, isso acontece {e(s["estilo"])}, com {e(s["essencia"])}. O ponto de atenção é {e(s["sombra"])}.{e(casa)}</p>')


def _doc_casal(p: dict, q: dict, carta: str) -> str:
    nota, leitura = _compat(p, q)
    dp, dq = NUM[p["num"]["destino"]], NUM[q["num"]["destino"]]
    ap = ano_pessoal(p["nasc"]); aq = ano_pessoal(q["nasc"])
    return (f'<section class="quebra"><p class="kicker">Vocês dois</p><h2>{e(p["primeiro"])} &amp; {e(q["primeiro"])}</h2>'
            f'<div class="grade4"><div><span>Sintonia</span><b>{nota}%</b></div><div><span>{e(p["primeiro"])}</span><b>{e(p["sol"])}</b></div>'
            f'<div><span>{e(q["primeiro"])}</span><b>{e(q["sol"])}</b></div><div><span>Destinos</span><b>{p["num"]["destino"]} + {q["num"]["destino"]}</b></div></div>'
            f'<div class="faixa">{e(leitura)}</div>'
            f'<h3>{e(p["primeiro"])}: {e(dp["arquetipo"])}</h3><p>{e(dp["amor"])}</p>'
            f'<h3>{e(q["primeiro"])}: {e(dq["arquetipo"])}</h3><p>{e(dq["amor"])}</p></section>'
            f'<section class="quebra"><p class="kicker">Na prática</p><h2>Onde se completam e onde se chocam</h2>'
            f'<div class="duas"><div><h4>O que {e(p["primeiro"])} traz</h4><ul>{"".join(f"<li>{e(x)}</li>" for x in dp["luz"])}</ul></div>'
            f'<div><h4>O que {e(q["primeiro"])} traz</h4><ul>{"".join(f"<li>{e(x)}</li>" for x in dq["luz"])}</ul></div></div>'
            f'<h3>Pontos de atrito</h3><p>{e(SIGNO[p["sol"]]["sombra"].capitalize())} de um lado, {e(SIGNO[q["sol"]]["sombra"])} do outro. '
            f'Quando a briga vier, lembrem: {e(dp["sombra"][0].lower())} ({e(p["primeiro"])}) e {e(dq["sombra"][0].lower())} ({e(q["primeiro"])}) '
            f'são os gatilhos mais comuns.</p><h3>O casal em {ANO_ALVO}</h3><p>{e(p["primeiro"])} vive o ano pessoal {ap} ({e(ANO[ap][0].lower())}) e '
            f'{e(q["primeiro"])} o ano {aq} ({e(ANO[aq][0].lower())}). {e(ANO[ap][1])}</p></section>'
            f'<section class="quebra"><p class="kicker">Combinados</p><h2>3 combinados para o casal</h2>'
            f'<div class="faixa"><b>1.</b> {e(COMBINADOS[astro.ELEMENTO[p["sol"]]])}</div>'
            f'<div class="faixa"><b>2.</b> {e(COMBINADOS[astro.ELEMENTO[q["sol"]]])}</div>'
            f'<div class="faixa"><b>3.</b> {e(dp["conselho"])} E para {e(q["primeiro"])}: {e(dq["conselho"].lower())}</div>'
            f'<h3>O que {e(p["primeiro"])} precisa ouvir</h3><p>{e(SIGNO[p["sol"]]["essencia"].capitalize())}: diga que reconhece isso. '
            f'É o que faz {e(p["primeiro"])} se sentir amada(o).</p><h3>O que {e(q["primeiro"])} precisa ouvir</h3><p>'
            f'{e(SIGNO[q["sol"]]["essencia"].capitalize())}: valorize isso em voz alta.</p></section>' + _secao_carta(p, carta, casal=q))


def _secao_carta(p: dict, carta: str, casal: dict | None = None) -> str:
    para = f'{p["primeiro"]} e {casal["primeiro"]}' if casal else p["primeiro"]
    return (f'<section class="quebra"><p class="kicker">Carta pessoal</p><h2>Para {e(para)}</h2><div class="carta">{_paragrafos(carta)}</div>'
            f'<p class="assin">Com carinho, Astral</p><div class="fim"><b>Quer conversar sobre o seu mapa?</b>'
            f'A sua guia no WhatsApp conhece este material e responde quando você precisar.</div></section>')


def _carta_padrao(p: dict, doc: str) -> str:
    d = NUM[p["num"]["destino"]]
    return (f"{p['primeiro']}, este material foi feito a partir do seu nome e da sua data, e nada nele é por acaso.\n"
            f"Você carrega a energia d{'a' if d['arquetipo'].startswith('A') else 'o'} {d['arquetipo'].split(' (')[0].replace('O ', '').lower()}: {d['chave']}. "
            f"Isso explica por que algumas coisas parecem tão naturais para você e outras pedem tanto esforço.\n"
            f"{d['conselho']}\n"
            f"Releia estas páginas quando precisar decidir algo importante. O seu mapa não manda na sua vida: ele mostra o caminho em que "
            f"você anda com mais força.")


def _gerar_carta(llm, p: dict, doc: str, contexto: str, foco: str) -> str:
    if not llm:
        return _carta_padrao(p, doc)
    pedido = (f"Escreva uma carta pessoal de 300 a 380 palavras para {p['primeiro']}, que comprou o material \"{TITULO_DOC[doc]}\".\n"
              f"Use SÓ estes dados (já calculados): {contexto}\nO que mais importa para a pessoa agora: {foco or 'não disse'}.\n"
              "Tom acolhedor, específico e esperançoso, em português do Brasil, segunda pessoa (você). Cite os números/signos pelo nome. "
              "Termine com um conselho prático para os próximos 30 dias. Sem markdown, sem título, sem assinatura, parágrafos separados por linha em branco. "
              "Não prometa cura, dinheiro ou volta de ex; não fale de saúde, remédio ou morte.")
    try:
        t = llm([{"role": "system", "content": "Você é a Astral, guia de numerologia e astrologia. Escreve com elegância e calor humano."},
                 {"role": "user", "content": pedido}]).strip()
        return t if len(t) > 400 else _carta_padrao(p, doc)
    except Exception as ex:
        log.warning("carta pela IA falhou: %s", ex)
        return _carta_padrao(p, doc)


def _foco(lead: dict) -> str:
    r = lead["respostas"]
    f = r.get("foco") or r.get("situacao") or ""
    return ", ".join(f) if isinstance(f, list) else str(f)


def montar_html(lead: dict, doc: str, marca: str, llm=None) -> str:
    p = _pessoa(lead)
    foco = _foco(lead)
    n = p["num"]
    base_ctx = (f"nome {p['nome']}, nascimento {p['nasc']:%d/%m/%Y}, destino {n['destino']}, expressão {n['expressao']}, alma {n['alma']}, "
                f"personalidade {n['personalidade']}, ano pessoal {ANO_ALVO} = {ano_pessoal(p['nasc'])}, Sol em {p['sol']}")
    if doc == "numerologia":
        corpo = _doc_numerologia(p, _gerar_carta(llm, p, doc, base_ctx, foco))
    elif doc == "ano2027":
        corpo = _doc_ano(p, _gerar_carta(llm, p, doc, base_ctx, foco) if lead["porta"] == "ano-2027" else None)
    elif doc == "mapa":
        mc = _mapa_completo(lead)
        pl = mc["mapa"]["planetas"]
        ctx = base_ctx + "; " + ", ".join(f"{k} em {v['signo']}" for k, v in pl.items()) + (
            "" if mc["sem_hora"] else f", ascendente em {mc['mapa']['ascendente']['signo']}")
        corpo = _doc_mapa(p, mc, _gerar_carta(llm, p, doc, ctx, foco))
    elif doc == "casal":
        q = _pessoa(lead, "2")
        nota, leitura = _compat(p, q)
        ctx = (f"pessoa 1: {p['primeiro']}, Sol em {p['sol']}, destino {n['destino']}; pessoa 2: {q['primeiro']}, Sol em {q['sol']}, "
               f"destino {q['num']['destino']}; sintonia {nota}% ({leitura}). Escreva a carta para o casal.")
        corpo = _doc_casal(p, q, _gerar_carta(llm, p, doc, ctx, foco))
    else:
        raise ValueError(doc)
    para = p["nome"].title() if doc != "casal" else f"{p['primeiro']} e {_pessoa(lead, '2')['primeiro']}"
    selo = {"numerologia": f"Destino {n['destino']}", "ano2027": f"Ano pessoal {ano_pessoal(p['nasc'])}",
            "mapa": f"Sol em {p['sol']}", "casal": "Sinastria"}[doc]
    css = CSS.replace("{fontes}", FONTES.as_uri()).replace("{marca}", marca)
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{e(TITULO_DOC[doc])}</title><style>{css}</style></head><body>'
            f'{_capa(TITULO_DOC[doc], para, marca, p["nome"] + doc, selo)}{corpo}</body></html>')


def pdf(html_txt: str) -> bytes:
    from weasyprint import HTML
    return HTML(string=html_txt, base_url=str(RAIZ)).write_pdf()


def _arquivo(doc: str, p_nome: str) -> str:
    base = astro._limpo(p_nome.split()[0]).title() or "Voce"
    return {"numerologia": f"Numerologia_{base}.pdf", "ano2027": f"Seu_2027_{base}.pdf", "mapa": f"Mapa_Astral_{base}.pdf",
            "casal": f"Casal_{base}.pdf"}[doc]


def documentos(lead: dict, itens: list[str]) -> list[str]:
    docs = []
    for i in itens:
        d = PRINCIPAL[lead["porta"]] if i == "principal" else i
        if d in TITULO_DOC and d not in docs:
            docs.append(d)
    return docs


def gerador(marca: str, llm=None):
    def gerar(lead: dict, itens: list[str]) -> list[tuple[str, bytes, str]]:
        nome = _pessoa(lead)["nome"]
        return [(_arquivo(d, nome), pdf(montar_html(lead, d, marca, llm)), "application/pdf") for d in documentos(lead, itens)]
    return gerar


# ------------------------------------------------------------------------------------------- montar no app
def carregar_ofertas(caminho: Path) -> dict[str, dict[str, Oferta]]:
    if not caminho.exists():
        return {}
    bruto = json.loads(caminho.read_text(encoding="utf-8"))
    return {porta: {cod: Oferta(codigo=cod, **o) for cod, o in itens.items()} for porta, itens in bruto.items() if not porta.startswith("_")}


def carregar_combos(caminho: Path) -> dict[str, dict[str, str]]:
    return json.loads(caminho.read_text(encoding="utf-8")).get("_combos", {}) if caminho.exists() else {}


def montar(app, cfg, llm=None, enviar_email=None) -> Funil:
    """Liga o funil no app. A guia no WhatsApp (bump "zap") é a IA do produtos_core.ia_zap (assinantes em ia_assinantes)."""
    import os
    marca = "Astral"
    ofertas = carregar_ofertas(RAIZ / "funil_ofertas.json")
    if os.environ.get("ASTRALAI_GUIA_ZAP") != "1":  # só vende a guia no WhatsApp depois que o chip do robô estiver ligado
        ofertas = {porta: {k: o for k, o in itens.items() if k != "zap"} for porta, itens in ofertas.items()}
    f = Funil(produto="astral", marca=marca, pasta_quizzes=str(RAIZ / "quizzes"), pasta_dados=os.path.join(cfg.dados, "funil"),
              ofertas=ofertas, previa=previa, gerar=gerador(marca, llm),
              cakto=Cakto(os.environ.get("CAKTO_CLIENT_ID", ""), os.environ.get("CAKTO_CLIENT_SECRET", "")),
              base_url=cfg.base_url, enviar_email=enviar_email,
              webhook_segredo=os.environ.get("ASTRALAI_FUNIL_WEBHOOK", "") or cfg.cakto_segredo,
              sdk_client_id=os.environ.get("CAKTO_SDK_CLIENT_ID", ""), pixel_id=os.environ.get("ASTRALAI_PIXEL", ""),
              tema={"fundo": "#0e0b1f", "card": "#171233", "card2": "#1f1842", "linha": "#2e2656", "cor": "#d4b06a", "cor2": "#9b7bff"},
              whatsapp_suporte="5562999671998", combos=carregar_combos(RAIZ / "funil_ofertas.json"))
    registrar(app, f)
    ia_zap.ligar(app, f, 7200001, prompt_guia, "ASTRALAI", "ASTRALAI_GUIA_ZAP", llm_base=cfg.llm_base, llm_key=cfg.llm_key, modelo=cfg.llm_modelo)
    return f


def prompt_guia(lead: dict) -> str:
    """Papel da Guia Astral no WhatsApp (bump). Leva o resumo do mapa e da numerologia da pessoa quando dá para calcular."""
    try:
        p = _pessoa(lead)
        base = json.dumps(p, ensure_ascii=False, default=str)[:1200]
    except Exception:  # noqa: BLE001
        base = ""
    return ("Você é a Guia Astral, astróloga, numeróloga e taróloga de IA. O cliente comprou o material personalizado e conversa "
            "com você no WhatsApp. Responde tudo de astrologia (mapa, trânsitos, compatibilidade, casas, retorno de Saturno), "
            "numerologia (ano pessoal, números do nome e da data), tarô (tire cartas quando pedirem e interprete), cristais, rituais "
            "simples, fases da lua, amor, dinheiro e carreira à luz do mapa. Fala com carinho, de forma concreta, sem enrolar, e "
            "sem prometer o que não depende dela. Dados calculados da pessoa: " + base)

