"""Funil do Astral (spec 106): quiz, prévia e PDF de cada porta."""
import os

os.environ["ASTRALAI_SEM_APP"] = "1"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import astro, funil_astral  # noqa: E402
from app.config import Config  # noqa: E402
from app.main import criar_app  # noqa: E402

GEO = {"cidade": "Goiânia", "estado": "Goiás", "pais": "BR", "lat": -16.68, "lon": -49.25, "fuso": "America/Sao_Paulo"}
CARTA = "Maria, " + "seu caminho pede coragem e calma. " * 20


@pytest.fixture
def c(tmp_path, monkeypatch):
    monkeypatch.setattr(astro, "geocodificar", lambda cidade, cliente=None: GEO)
    app = criar_app(Config(dados=str(tmp_path), segredo_sessao="s", dev=True), llm=lambda m: CARTA)
    return TestClient(app)


RESP = {
    "numerologia": {"nome": "Maria Aparecida Souza", "nascimento": "1990-07-14", "foco": "amor"},
    "mapa": {"nome": "Maria Aparecida Souza", "nascimento": "1990-07-14", "hora": "14:30", "cidade": "Goiânia, GO"},
    "ano-2027": {"nome": "Maria Aparecida Souza", "nascimento": "1990-07-14"},
    "casal": {"nome": "Maria Aparecida Souza", "nascimento": "1990-07-14", "nome2": "Carlos Eduardo Rocha", "nascimento2": "1987-11-02"},
}


@pytest.mark.parametrize("porta", list(RESP))
def test_pagina_quiz_e_previa(c, porta):
    assert c.get(f"/q/{porta}").status_code == 200
    q = c.get(f"/api/funil/quiz/{porta}").json()
    assert q["passos"] and q["marca"] == "Astral"
    r = c.post("/api/funil/lead", json={"porta": porta, "respostas": RESP[porta], "dados": {"email": "a@b.com"}})
    assert r.status_code == 200, r.text
    pv = r.json()["previa"]
    assert pv["titulo"].startswith("Maria") and pv["bloqueado"]


def test_mapa_sem_hora_nao_mostra_ascendente(c):
    r = c.post("/api/funil/lead", json={"porta": "mapa", "respostas": dict(RESP["mapa"], hora=""), "dados": {}})
    assert r.json()["previa"]["destaques"][2]["valor"] == "?"


def test_dados_ruins_dao_erro_legivel(c):
    r = c.post("/api/funil/lead", json={"porta": "numerologia", "respostas": {"nome": "Maria", "nascimento": "1990-07-14"}, "dados": {}})
    assert r.status_code == 400 and "nome" in r.json()["detail"].lower()
    r = c.post("/api/funil/lead", json={"porta": "numerologia", "respostas": {"nome": "Maria Souza", "nascimento": "3000-01-01"}, "dados": {}})
    assert r.status_code == 400


def test_ano_pessoal_e_meses():
    assert funil_astral.ano_pessoal(astro.dt.date(1990, 7, 14), 2027) == 5   # 1+4+0+7+2+0+2+7 = 23 -> 5
    assert funil_astral.meses_pessoais(5)[:3] == [6, 7, 8]


def test_documentos_pelos_itens():
    lead = {"porta": "numerologia"}
    assert funil_astral.documentos(lead, ["principal", "ano2027", "zap"]) == ["numerologia", "ano2027"]
    assert funil_astral.documentos({"porta": "mapa"}, ["principal", "numerologia"]) == ["mapa", "numerologia"]


@pytest.mark.parametrize("porta,doc", [("numerologia", "numerologia"), ("mapa", "mapa"), ("ano-2027", "ano2027"), ("casal", "casal")])
def test_pdf_de_cada_documento(monkeypatch, porta, doc):
    monkeypatch.setattr(astro, "geocodificar", lambda cidade, cliente=None: GEO)
    lead = {"id": "x", "porta": porta, "respostas": RESP[porta], "dados": {}}
    h = funil_astral.montar_html(lead, doc, "Astral", llm=lambda m: CARTA)
    assert "coragem e calma" in h
    try:
        import weasyprint  # noqa: F401
    except (ImportError, OSError):
        pytest.skip("WeasyPrint sem Pango nesta máquina")
    pdf = funil_astral.pdf(h)
    assert pdf[:5] == b"%PDF-" and len(pdf) > 30000


def test_carta_cai_no_padrao_se_ia_falhar():
    lead = {"id": "x", "porta": "numerologia", "respostas": RESP["numerologia"], "dados": {}}
    def quebra(m):
        raise RuntimeError("fora")
    assert "Maria, este material" in funil_astral.montar_html(lead, "numerologia", "Astral", llm=quebra)


def test_toda_combinacao_de_adicionais_tem_oferta():
    from pathlib import Path
    raiz = Path(funil_astral.RAIZ) / "funil_ofertas.json"
    ofs, combos = funil_astral.carregar_ofertas(raiz), funil_astral.carregar_combos(raiz)
    for porta, itens in ofs.items():
        extras = sorted(k for k in itens if k != "principal")
        for chave in [extras[0], extras[1], "+".join(extras)]:
            assert combos[porta].get(chave), (porta, chave)


def test_guia_zap_so_aparece_com_o_robo_ligado(tmp_path, monkeypatch):
    monkeypatch.delenv("ASTRALAI_GUIA_ZAP", raising=False)
    c = TestClient(criar_app(Config(dados=str(tmp_path / "a"), segredo_sessao="s", dev=True), llm=lambda m: CARTA))
    assert "zap" not in [o["codigo"] for o in c.get("/api/funil/quiz/numerologia").json()["ofertas"]]
    monkeypatch.setenv("ASTRALAI_GUIA_ZAP", "1")
    c = TestClient(criar_app(Config(dados=str(tmp_path / "b"), segredo_sessao="s", dev=True), llm=lambda m: CARTA))
    assert "zap" in [o["codigo"] for o in c.get("/api/funil/quiz/numerologia").json()["ofertas"]]
