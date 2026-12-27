"""Mede a Lei dos 60 dias a partir do Painel-Oncologia.

Três coisas que os painéis oficiais não mostram juntas:

  1. a proporção de casos que começaram o tratamento fora do prazo legal,
     por município e por região de saúde, ano a ano;
  2. o mesmo recorte por estadiamento, porque esperar num tumor inicial e num
     avançado não é a mesma coisa;
  3. o tamanho do buraco de registro, os casos sem informação de tratamento,
     que são contados e exibidos em vez de descartados em silêncio.

Uso:
    python pipelines/fila-oncologia/construir_fila.py
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import statistics as st
import sys
from datetime import date
from pathlib import Path

FONTE = "TabNet/DATASUS — Painel-Oncologia (Lei 12.732/2012)"
UF = {11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA", 16: "AP", 17: "TO", 21: "MA",
      22: "PI", 23: "CE", 24: "RN", 25: "PB", 26: "PE", 27: "AL", 28: "SE", 29: "BA",
      31: "MG", 32: "ES", 33: "RJ", 35: "SP", 41: "PR", 42: "SC", 43: "RS", 50: "MS",
      51: "MT", 52: "GO", 53: "DF"}
ATE30, DE31A60, MAIS60, SEMINFO = "Até 30 dias", "31 - 60 dias", "Mais de 60", "Sem informação de tratamento"
# Se o DATASUS renomear uma faixa, a conta não pode continuar devolvendo zero
# em silêncio e desenhar uma melhora que não existe.
FAIXAS_ESPERADAS = {ATE30, DE31A60, MAIS60, SEMINFO}
MINIMO_CASOS = 30          # abaixo disso a proporção é ruído


def consertar(s: str) -> str:
    if "Ã" not in s and "Â" not in s:
        return s
    try:
        return s.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


def inteiro(cru: str) -> int:
    cru = (cru or "").strip()
    if cru in ("-", "", "...", ".."):
        return 0
    try:
        return int(float(cru.replace(".", "").replace(",", ".")))
    except ValueError:
        return 0


def ler(caminho: Path, faixas_esperadas: set[str] | None = FAIXAS_ESPERADAS
        ) -> tuple[list[str], list[tuple[str, dict[str, int]]]]:
    """Devolve as colunas de faixa e as linhas, cada uma com seu rótulo.

    Com faixas_esperadas None, aceita qualquer conjunto de colunas: é o caso do
    tempo detalhado, que tem faixas próprias e mais finas.
    """
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    leitor = list(csv.reader(linhas, delimiter=";"))
    cabecalho = [c.strip() for c in leitor[0]]
    faixas = [c for c in cabecalho[1:] if c and not c.lower().startswith("total")]
    if faixas_esperadas is None:
        return _linhas(leitor, faixas)
    FAIXAS_ESPERADAS = faixas_esperadas  # noqa: F841 — mantém a mensagem abaixo
    inesperadas = set(faixas) - FAIXAS_ESPERADAS
    ausentes = FAIXAS_ESPERADAS - set(faixas)
    if inesperadas or ausentes:
        raise SystemExit(
            f"{caminho.name}: as faixas de tempo mudaram. "
            f"Novas: {sorted(inesperadas) or 'nenhuma'}. "
            f"Sumiram: {sorted(ausentes) or 'nenhuma'}. "
            "Atualize FAIXAS_ESPERADAS depois de conferir o que o DATASUS mudou.")

    return _linhas(leitor, faixas)


def _linhas(leitor, faixas):
    saida = []
    for linha in leitor[1:]:
        if not linha or not linha[0].strip() or linha[0].strip().lower().startswith("total"):
            continue
        rotulo = consertar(linha[0].strip())
        valores = {f: inteiro(linha[1 + i]) for i, f in enumerate(faixas)}
        saida.append((rotulo, valores))
    return faixas, saida


def metricas(v: dict[str, int]) -> dict:
    tratados = v.get(ATE30, 0) + v.get(DE31A60, 0) + v.get(MAIS60, 0)
    sem_info = v.get(SEMINFO, 0)
    total = tratados + sem_info
    return {
        "ate_30": v.get(ATE30, 0),
        "de_31_a_60": v.get(DE31A60, 0),
        "mais_de_60": v.get(MAIS60, 0),
        "sem_informacao": sem_info,
        "tratados": tratados,
        "total": total,
        "pct_acima_60": round(100 * v.get(MAIS60, 0) / tratados, 2) if tratados else None,
        "pct_sem_informacao": round(100 * sem_info / total, 2) if total else None,
    }


# Faixas do tempo detalhado que estão além do prazo da lei, em ordem.
ALEM_DO_PRAZO = ("61 a 90 dias", "91 a 120 dias", "121 dias a 300 dias",
                 "301 dias a 365 dias", "366 a 730 dias", "mais de dois anos")
MINIMO_SERVICO = 500   # abaixo disso a proporção de um serviço oscila demais


def cauda(faixas: list[str], linhas: list[tuple[str, dict[str, int]]]) -> dict:
    """Quanto esperam os que passaram do prazo.

    "Acima de 60 dias" junta quem esperou 61 dias com quem esperou dois anos, e
    essas duas coisas não são o mesmo problema. O tempo detalhado abre isso.
    """
    total: dict[str, int] = {}
    for _, valores in linhas:
        for faixa, n in valores.items():
            total[faixa] = total.get(faixa, 0) + n

    ausentes = [f for f in ALEM_DO_PRAZO if f not in total]
    if ausentes:
        raise SystemExit(
            f"por_tempo_detalhado: faltam as faixas {ausentes}. "
            f"Tem: {sorted(total)}. O DATASUS mudou a classificação do tempo.")

    tratados = sum(n for f, n in total.items() if not f.lower().startswith("sem informa"))
    atrasados = sum(total[f] for f in ALEM_DO_PRAZO)
    if not atrasados:
        return {}
    antes = sum(n for f, n in total.items() if f.strip().startswith("-"))
    acumulado, degraus = 0, []
    for faixa in ALEM_DO_PRAZO:
        acumulado += total[faixa]
        degraus.append({"rotulo": faixa, "casos": total[faixa],
                        "pct_dos_atrasados": round(100 * total[faixa] / atrasados, 1),
                        "acumulado": round(100 * acumulado / atrasados, 1)})
    alem = lambda desde: sum(total[f] for f in ALEM_DO_PRAZO[desde:])
    return {
        "tratados": tratados,
        "atrasados": atrasados,
        "faixas": degraus,
        "acima_de_120_dias": alem(2),
        "pct_dos_atrasados_acima_de_120": round(100 * alem(2) / atrasados, 1),
        "acima_de_um_ano": alem(4),
        "pct_dos_atrasados_acima_de_um_ano": round(100 * alem(4) / atrasados, 1),
        "antes_do_laudo": antes,
        "pct_antes_do_laudo": round(100 * antes / tratados, 1) if tratados else None,
    }


def servicos(linhas: list[tuple[str, dict[str, int]]]) -> dict:
    """Onde a demora é produzida: o serviço que trata, não a cidade onde se mora."""
    reg = []
    for rotulo, v in linhas:
        m = metricas(v)
        if m["tratados"] < MINIMO_SERVICO:
            continue
        codigo, _, nome = rotulo.partition("-")
        reg.append({"codigo": codigo.strip(), "servico": nome.strip() or rotulo,
                    "tratados": m["tratados"], "pct_acima_60": m["pct_acima_60"]})
    if not reg:
        return {}
    reg.sort(key=lambda r: -(r["pct_acima_60"] or 0))
    pcts = sorted(r["pct_acima_60"] for r in reg)
    quantil = lambda q: round(pcts[min(len(pcts) - 1, int(q * len(pcts)))], 1)
    return {
        "minimo_casos": MINIMO_SERVICO,
        "unidades": len(reg),
        "casos": sum(r["tratados"] for r in reg),
        "mediana": round(st.median(pcts), 1),
        "p10": quantil(0.10),
        "p90": quantil(0.90),
        "piores": reg[:12],
        "melhores": reg[-12:][::-1],
    }


def intervalo_por_ano(serie: list[dict]) -> list[dict]:
    """Por ano de diagnóstico, o piso e o teto do que se pode afirmar.

    A largura do intervalo é a própria medida de quanto o registro cobre. Ela
    é estreita até 2017 e explode em 2018, que é justamente o ano em que a
    proporção publicada "melhora". Ver as duas coisas juntas é o ponto.
    """
    saida = []
    for linha in serie:
        d = linha["total"]
        if not d or not linha["tratados"]:
            continue
        saida.append({
            "ano": linha["rotulo"],
            "publicado": linha["pct_acima_60"],
            "piso": round(100 * linha["mais_de_60"] / d, 1),
            "teto": round(100 * (linha["mais_de_60"] + linha["sem_informacao"]) / d, 1),
            "diagnosticados": d,
            "pct_sem_registro": round(100 * linha["sem_informacao"] / d, 1),
        })
    return saida


# Habilitações do CNES que implicam radioterapia própria.
HABILITACOES_RADIO = ("1701", "1702", "1703", "1704", "1707", "1712", "1713")
# Todas as habilitações de oncologia, com ou sem radioterapia.
HABILITACOES_ONCO = tuple(f"17{n:02d}" for n in range(1, 15))


def capacidade(caminho_cnes: Path, registros: list[dict], ano: str) -> dict:
    """Testa se ter serviço de radioterapia por perto encurta a espera.

    A hipótese é a leitura natural do corte por modalidade: radioterapia é
    lenta porque o equipamento é escasso e concentrado, logo região sem
    serviço deveria esperar mais. O teste é direto, e o resultado não
    confirma. Fica publicado assim: a página mostra o teste, não só os
    achados que deram certo.
    """
    import csv as _csv
    import io as _io

    linhas = list(_csv.reader(_io.StringIO(caminho_cnes.read_text(encoding="utf-8")),
                              delimiter=";"))
    inicio = next((i for i, l in enumerate(linhas) if len(l) > 10), None)
    if inicio is None:
        return {}
    cabecalho = [c.strip() for c in linhas[inicio]]
    col = lambda codigos: [i for i, c in enumerate(cabecalho)
                           if any(re.search(rf"\b{k}\b", c) for k in codigos)]
    i_radio, i_onco = col(HABILITACOES_RADIO), col(HABILITACOES_ONCO)
    if not i_radio:
        raise SystemExit(
            "cnes_habilitacao_regiao.csv: não achei as colunas de habilitação de "
            f"radioterapia {HABILITACOES_RADIO}. O CNES mudou a codificação.")

    por_regiao = {}
    for l in linhas[inicio + 1:]:
        if not l or not l[0].strip() or l[0].lower().startswith("total"):
            continue
        m = re.match(r"(\d+)", l[0].strip())
        if not m:
            continue
        por_regiao[m.group(1)] = (
            sum(inteiro(l[i]) for i in i_radio if i < len(l)),
            sum(inteiro(l[i]) for i in i_onco if i < len(l)))

    casado = []
    for r in registros:
        if r["ano_diagnostico"] != ano or r["tratados"] < MINIMO_CASOS:
            continue
        par = por_regiao.get(str(r["codigo"]))
        if par is None or r["pct_acima_60"] is None:
            continue
        casado.append({"pct": r["pct_acima_60"], "tratados": r["tratados"],
                       "radio": par[0], "onco": par[1]})
    if len(casado) < 50:
        return {}

    def grupo(rotulo, filtro):
        g = [c for c in casado if filtro(c)]
        return {"rotulo": rotulo, "regioes": len(g),
                "mediana": round(st.median([c["pct"] for c in g]), 1) if g else None,
                "tratados": sum(c["tratados"] for c in g)}

    xs = [1000 * c["radio"] / c["tratados"] for c in casado]
    ys = [c["pct"] for c in casado]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    r_pearson = (sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy)
                 if sx and sy else None)

    return {
        "ano": ano,
        "regioes": len(casado),
        "com_radioterapia": sum(1 for c in casado if c["radio"] > 0),
        "grupos": [
            grupo("Nenhuma habilitação de oncologia", lambda c: c["onco"] == 0),
            grupo("Oncologia sem radioterapia", lambda c: c["onco"] > 0 and c["radio"] == 0),
            grupo("Com radioterapia", lambda c: c["radio"] > 0),
        ],
        "correlacao": round(r_pearson, 3) if r_pearson is not None else None,
    }


def fluxo(residencia: list[dict], tratamento: list[dict], ano: str) -> dict:
    """Quanto cada região trata do que ela própria diagnostica.

    O teste de capacidade do CNES não explicou a espera, e a razão provável era
    que residência não é onde se trata. Isto mede a travessia: a razão entre
    casos tratados NA região e casos tratados DA região. Abaixo de 1, a região
    manda gente para fora.

    É fluxo líquido, não origem-destino. Uma região pode exportar e importar ao
    mesmo tempo, e o TabNet não devolve a matriz entre regiões de saúde. Então
    dá para dizer quem depende de fora, não para dizer para onde cada um vai.
    """
    de_casa = {r["codigo"]: r for r in residencia
               if r["ano_diagnostico"] == ano and r["tratados"] >= MINIMO_CASOS}
    aqui = {r["codigo"]: r["tratados"] for r in tratamento
            if r["ano_diagnostico"] == ano}
    if len(de_casa) < 50:
        return {}

    regioes = []
    for codigo, r in de_casa.items():
        if r["pct_acima_60"] is None:
            continue
        regioes.append({
            "codigo": codigo,
            "regiao": r.get("regiao_saude") or codigo,
            "uf": r.get("uf"),
            "tratados_da_regiao": r["tratados"],
            "tratados_na_regiao": aqui.get(codigo, 0),
            "autossuficiencia": round(aqui.get(codigo, 0) / r["tratados"], 3),
            "pct_acima_60": r["pct_acima_60"],
        })
    if not regioes:
        return {}

    regioes.sort(key=lambda x: x["autossuficiencia"])
    n = len(regioes)
    quartis = []
    for i, rotulo in enumerate(("Q1 trata quase nada do que diagnostica", "Q2", "Q3",
                                "Q4 trata o que diagnostica, ou mais")):
        g = regioes[i * n // 4:(i + 1) * n // 4] if i < 3 else regioes[3 * n // 4:]
        if not g:
            continue
        quartis.append({
            "rotulo": rotulo,
            "regioes": len(g),
            "autossuficiencia_mediana": round(st.median(x["autossuficiencia"] for x in g), 2),
            "mediana_acima_60": round(st.median(x["pct_acima_60"] for x in g), 1),
            "tratados": sum(x["tratados_da_regiao"] for x in g),
        })

    xs = [x["autossuficiencia"] for x in regioes]
    ys = [x["pct_acima_60"] for x in regioes]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return {
        "ano": ano,
        "regioes": n,
        "dependentes": sum(1 for x in regioes if x["autossuficiencia"] < 0.5),
        "autossuficientes": sum(1 for x in regioes if x["autossuficiencia"] >= 1),
        "quartis": quartis,
        "correlacao": round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy), 3)
                      if sx and sy else None,
        "mais_dependentes": regioes[:10],
        "polos": sorted(regioes, key=lambda x: -x["autossuficiencia"])[:10],
    }


def escopo_da_lei(diagnosticos: list[dict]) -> dict:
    """Separa o que a Lei 12.732 cobre do que ela não cobre.

    O painel devolve quatro grupos de diagnóstico, e só um deles é o da lei:
    "Neoplasias Malignas (Lei no 12.732/12)". Os outros três, in situ,
    comportamento incerto e C44+C73, estão fora da garantia de 60 dias e são
    justamente onde muita gente não tem indicação de tratamento. Misturar os
    quatro dilui o número para baixo e infla o buraco de registro, então o
    recorte da lei sai separado.
    """
    dentro = [l for l in diagnosticos if "Lei" in l["rotulo"]]
    if len(dentro) != 1:
        raise SystemExit(
            "por_diagnostico: esperava exatamente um grupo da Lei 12.732 e achei "
            f"{len(dentro)}. Rótulos: {[l['rotulo'] for l in diagnosticos]}. "
            "O DATASUS mudou a classificação; confira antes de publicar.")
    lei = dentro[0]
    fora = [l for l in diagnosticos if l is not lei]
    tratados, acima, sem = lei["tratados"], lei["mais_de_60"], lei["sem_informacao"]
    diagnosticados = tratados + sem
    if not diagnosticados or not tratados:
        return {}
    sem_fora = sum(l["sem_informacao"] for l in fora)
    return {
        "rotulo": lei["rotulo"],
        "tratados": tratados,
        "sem_registro": sem,
        "diagnosticados": diagnosticados,
        "pct_acima_60_entre_tratados": round(100 * acima / tratados, 1),
        "piso_sobre_diagnosticados": round(100 * acima / diagnosticados, 1),
        "teto_sobre_diagnosticados": round(100 * (acima + sem) / diagnosticados, 1),
        "fora_do_escopo": [
            {"rotulo": l["rotulo"], "tratados": l["tratados"],
             "pct_acima_60": l["pct_acima_60"], "sem_registro": l["sem_informacao"]}
            for l in fora
        ],
        "sem_registro_fora_do_escopo": sem_fora,
        "pct_do_buraco_fora_do_escopo": round(100 * sem_fora / (sem + sem_fora), 1)
            if (sem + sem_fora) else None,
    }


def cobertura(serie: list[dict], sem_registro: int) -> dict:
    """O que o percentual publicado cobre, e entre que limites fica a verdade.

    O percentual é sempre sobre casos tratados. Quem nunca aparece como tratado
    fica fora dele, e esse grupo é grande. Não dá para dizer o que aconteceu com
    essas pessoas: há quem não tenha indicação de tratamento (a Portaria 876/2013
    prevê isso), quem tenha tratado fora do SUS, e quem simplesmente não foi
    registrado. Então em vez de um número só, os dois extremos aritméticos.
    """
    tratados = sum(l["tratados"] for l in serie)
    acima = sum(l["mais_de_60"] for l in serie)
    diagnosticados = tratados + sem_registro
    if not diagnosticados or not tratados:
        return {}
    return {
        "diagnosticados": diagnosticados,
        "tratados": tratados,
        "sem_registro": sem_registro,
        "pct_sem_registro": round(100 * sem_registro / diagnosticados, 1),
        "pct_acima_60_entre_tratados": round(100 * acima / tratados, 1),
        "piso_sobre_diagnosticados": round(100 * acima / diagnosticados, 1),
        "teto_sobre_diagnosticados": round(100 * (acima + sem_registro) / diagnosticados, 1),
    }


def separar_codigo(rotulo: str) -> tuple[str, str]:
    m = re.match(r"^(\d{4,6})\s+(.*)$", rotulo)
    return (m.group(1), m.group(2)) if m else ("", rotulo)


def construir(entrada: Path, saida: Path) -> dict:
    saida.mkdir(parents=True, exist_ok=True)
    resumo: dict = {"fonte": FONTE, "extraido_em": date.today().isoformat()}

    # --- séries nacionais por recorte ---
    for nome in ("por_ano_tratamento", "por_ano_diagnostico", "por_estadiamento",
                 "por_diagnostico", "por_modalidade", "por_faixa_etaria"):
        arquivo = entrada / f"{nome}.csv"
        if not arquivo.exists():
            continue
        _, linhas = ler(arquivo)
        # "Sem informação de tratamento" vem como se fosse mais um ano, ou mais
        # um estádio. Não é: é o conjunto de casos que nunca entrou em nenhuma
        # dessas categorias. Deixar na série faria o painel desenhá-lo como
        # período, então ele sai e vira um bloco próprio.
        serie = [(r, v) for r, v in linhas if r != SEMINFO]
        fora = [(r, v) for r, v in linhas if r == SEMINFO]
        resumo[nome] = [{"rotulo": r, **metricas(v)} for r, v in serie]
        if fora:
            resumo[f"{nome}_sem_registro"] = metricas(fora[0][1])["sem_informacao"]

    resumo["cobertura"] = cobertura(resumo.get("por_ano_tratamento", []),
                                    resumo.get("por_ano_tratamento_sem_registro", 0))
    if "por_diagnostico" in resumo:
        resumo["escopo_da_lei"] = escopo_da_lei(resumo["por_diagnostico"])
    if "por_ano_diagnostico" in resumo:
        resumo["intervalo_por_ano"] = intervalo_por_ano(resumo["por_ano_diagnostico"])

    detalhado = entrada / "por_tempo_detalhado.csv"
    if detalhado.exists():
        resumo["cauda"] = cauda(*ler(detalhado, faixas_esperadas=None))

    estab = entrada / "por_estabelecimento.csv"
    if estab.exists():
        resumo["servicos"] = servicos(ler(estab)[1])

    # --- geografia, ano a ano ---
    registros_regiao: list[dict] = []
    registros_tratamento: list[dict] = []
    for nivel, rotulo_col in (("municipal", "municipio"), ("regiao_saude", "regiao_saude"),
                              ("regiao_tratamento", "regiao_saude")):
        registros = []
        for arquivo in sorted(entrada.glob(f"{nivel}_*.csv")):
            ano = arquivo.stem.rsplit("_", 1)[1]
            _, linhas = ler(arquivo)
            for r, v in linhas:
                codigo, nome = separar_codigo(r)
                if not codigo:
                    continue
                registros.append({"codigo": codigo, rotulo_col: nome,
                                  "uf": UF.get(int(codigo[:2]), ""),
                                  "ano_diagnostico": ano, **metricas(v)})
        if not registros:
            continue
        with (saida / f"tempo_tratamento_{nivel}.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(registros[0]))
            w.writeheader()
            w.writerows(registros)
        if nivel == "regiao_saude":
            registros_regiao = registros
        if nivel == "regiao_tratamento":
            registros_tratamento = registros
        resumo[f"{nivel}_registros"] = len(registros)
        resumo[f"{nivel}_unidades"] = len({r["codigo"] for r in registros})

        # Fila de revisão do último ano com volume, só onde o número significa algo.
        anos = sorted({r["ano_diagnostico"] for r in registros})
        ultimo = max(anos, key=lambda a: sum(r["tratados"] for r in registros
                                             if r["ano_diagnostico"] == a))
        elegiveis = [r for r in registros
                     if r["ano_diagnostico"] == ultimo and r["tratados"] >= MINIMO_CASOS]
        elegiveis.sort(key=lambda r: -(r["pct_acima_60"] or 0))
        resumo[f"{nivel}_ano_referencia"] = ultimo
        resumo[f"{nivel}_com_volume"] = len(elegiveis)

        # O piso de volume esconde municípios. Dizer quantos não basta: o que
        # importa é quanta fila fica de fora junto com eles.
        do_ano = [r for r in registros if r["ano_diagnostico"] == ultimo]
        tratados_ano = sum(r["tratados"] for r in do_ano)
        if tratados_ano:
            resumo[f"{nivel}_fora_do_piso"] = len([r for r in do_ano if r["tratados"] > 0]) - len(elegiveis)
            resumo[f"{nivel}_pct_casos_cobertos"] = round(
                100 * sum(r["tratados"] for r in elegiveis) / tratados_ano, 1)
        if elegiveis:
            resumo[f"{nivel}_mediana_pct_acima_60"] = round(
                st.median([r["pct_acima_60"] for r in elegiveis]), 2)
            resumo[f"{nivel}_piores"] = [
                {k: r[k] for k in ("codigo", rotulo_col, "uf", "tratados", "pct_acima_60")}
                for r in elegiveis[:15]]

    # --- capacidade instalada, contra a espera, na mesma região ---
    cnes = entrada / "cnes_habilitacao_regiao.csv"
    if cnes.exists() and registros_regiao and resumo.get("regiao_saude_ano_referencia"):
        resumo["capacidade"] = capacidade(
            cnes, registros_regiao, resumo["regiao_saude_ano_referencia"])
        competencia = entrada / "cnes_competencia.txt"
        if competencia.exists() and resumo.get("capacidade"):
            resumo["capacidade"]["competencia"] = competencia.read_text(encoding="utf-8").strip()

    # --- fluxo: quem trata o que diagnostica e quem manda para fora ---
    if registros_regiao and registros_tratamento and resumo.get("regiao_saude_ano_referencia"):
        resumo["fluxo"] = fluxo(registros_regiao, registros_tratamento,
                                resumo["regiao_saude_ano_referencia"])

    (saida / "resumo_fila.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return resumo


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--entrada", default="pipelines/fila-oncologia/bruto")
    p.add_argument("--saida", default="public/dashboards/fila-oncologica/data")
    args = p.parse_args()
    r = construir(Path(args.entrada), Path(args.saida))

    print(f"municípios: {r.get('municipal_unidades')} unidades, "
          f"{r.get('municipal_registros')} registros", flush=True)
    print(f"ano de referência: {r.get('municipal_ano_referencia')}, "
          f"{r.get('municipal_com_volume')} municípios com ao menos {MINIMO_CASOS} casos tratados",
          flush=True)
    print(f"mediana municipal acima de 60 dias: {r.get('municipal_mediana_pct_acima_60')}%", flush=True)
    for linha in r.get("por_ano_tratamento", []):
        print(f"  {linha['rotulo']}: {linha['pct_acima_60']}% acima de 60 dias "
              f"({linha['tratados']:,} tratados)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
