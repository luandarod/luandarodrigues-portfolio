"""Compara o resumo recém-construído com o da execução anterior.

A conferência estrutural pega tabela vazia e contagem que não bate. O que ela
não pega é deriva: um número que continua existindo e muda para um valor
implausível. Uma fila que melhora vinte pontos de um mês para o outro não é
boa notícia, é defeito de leitura.

Uso, dentro do workflow, depois de construir e antes de publicar:
    git show HEAD:caminho/resumo_fila.json > /tmp/anterior.json
    python pipelines/fila-oncologia/conferir_regressao.py --anterior /tmp/anterior.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# métrica -> quanto ela pode andar entre duas execuções
TOLERANCIA_PP = 12.0        # pontos percentuais, para proporções
QUEDA_MAXIMA = 0.05         # 5%, para contagens que só deviam crescer


def comparar(antes: dict, agora: dict) -> list[str]:
    problemas: list[str] = []

    for campo in ("municipal_unidades", "regiao_saude_unidades",
                  "municipal_registros", "municipal_com_volume"):
        a, b = antes.get(campo), agora.get(campo)
        if not isinstance(a, int) or not isinstance(b, int) or a == 0:
            continue
        if b < a * (1 - QUEDA_MAXIMA):
            problemas.append(f"{campo} caiu de {a:,} para {b:,}")

    serie_antes = {l["rotulo"]: l for l in antes.get("por_ano_tratamento", [])}
    for linha in agora.get("por_ano_tratamento", []):
        velho = serie_antes.get(linha["rotulo"])
        if not velho:
            continue
        pa, pb = velho.get("pct_acima_60"), linha.get("pct_acima_60")
        if pa is None or pb is None:
            continue
        if abs(pb - pa) > TOLERANCIA_PP:
            problemas.append(
                f"{linha['rotulo']}: proporção acima de 60 dias saltou de {pa}% para {pb}%")
        if velho.get("tratados", 0) and linha.get("tratados", 0) < velho["tratados"] * (1 - QUEDA_MAXIMA):
            problemas.append(
                f"{linha['rotulo']}: casos tratados caíram de "
                f"{velho['tratados']:,} para {linha['tratados']:,}")

    ca, cb = antes.get("cobertura") or {}, agora.get("cobertura") or {}
    if ca and not cb:
        problemas.append("o bloco de cobertura desapareceu")
    for campo in ("pct_sem_registro", "piso_sobre_diagnosticados",
                  "teto_sobre_diagnosticados", "pct_acima_60_entre_tratados"):
        a, b = ca.get(campo), cb.get(campo)
        if a is not None and b is not None and abs(b - a) > TOLERANCIA_PP:
            problemas.append(f"cobertura.{campo} saltou de {a}% para {b}%")

    xa, xb = antes.get("cauda") or {}, agora.get("cauda") or {}
    if xa and not xb:
        problemas.append("o bloco da cauda desapareceu")
    for campo in ("pct_dos_atrasados_acima_de_120", "pct_dos_atrasados_acima_de_um_ano",
                  "pct_antes_do_laudo"):
        a, b = xa.get(campo), xb.get(campo)
        if a is not None and b is not None and abs(b - a) > TOLERANCIA_PP:
            problemas.append(f"cauda.{campo} saltou de {a}% para {b}%")

    sa, sb = antes.get("servicos") or {}, agora.get("servicos") or {}
    if sa and not sb:
        problemas.append("o bloco de serviços desapareceu")
    for campo in ("mediana", "p10", "p90"):
        a, b = sa.get(campo), sb.get(campo)
        if a is not None and b is not None and abs(b - a) > TOLERANCIA_PP:
            problemas.append(f"servicos.{campo} saltou de {a}% para {b}%")
    if sa.get("unidades") and sb.get("unidades", 0) < sa["unidades"] * (1 - QUEDA_MAXIMA):
        problemas.append(f"serviços caíram de {sa['unidades']} para {sb.get('unidades')}")

    ia, ib = antes.get("intervalo_por_ano") or [], agora.get("intervalo_por_ano") or []
    if ia and not ib:
        problemas.append("o intervalo por ano desapareceu")
    porano = {l["ano"]: l for l in ia}
    for linha in ib:
        velho = porano.get(linha["ano"])
        if velho and abs(linha["publicado"] - velho["publicado"]) > TOLERANCIA_PP:
            problemas.append(
                f"intervalo {linha['ano']}: publicado saltou de "
                f"{velho['publicado']}% para {linha['publicado']}%")

    fa, fb = antes.get("fluxo") or {}, agora.get("fluxo") or {}
    if fa and not fb:
        problemas.append("o bloco de fluxo desapareceu")
    if fa.get("dependentes") and fb.get("dependentes") is not None:
        if abs(fb["dependentes"] - fa["dependentes"]) > fa["dependentes"] * 0.3:
            problemas.append(
                f"fluxo: regiões dependentes foram de {fa['dependentes']} para {fb['dependentes']}")
    for i, q in enumerate(fa.get("quartis", [])):
        atual = fb.get("quartis", [])
        if i < len(atual) and abs(atual[i]["mediana_acima_60"] - q["mediana_acima_60"]) > TOLERANCIA_PP:
            problemas.append(
                f"fluxo/{q['rotulo']}: mediana saltou de "
                f"{q['mediana_acima_60']}% para {atual[i]['mediana_acima_60']}%")

    ka, kb = antes.get("capacidade") or {}, agora.get("capacidade") or {}
    if ka and not kb:
        problemas.append("o teste de capacidade desapareceu")
    if ka.get("correlacao") is not None and kb.get("correlacao") is not None:
        if abs(kb["correlacao"] - ka["correlacao"]) > 0.3:
            problemas.append(
                f"capacidade: a correlação saltou de {ka['correlacao']} para {kb['correlacao']}")
    for i, g_antes in enumerate(ka.get("grupos", [])):
        g_agora = (kb.get("grupos") or [None] * (i + 1))[i] if i < len(kb.get("grupos", [])) else None
        if g_agora and g_antes.get("mediana") is not None and g_agora.get("mediana") is not None:
            if abs(g_agora["mediana"] - g_antes["mediana"]) > TOLERANCIA_PP:
                problemas.append(
                    f"capacidade/{g_antes['rotulo']}: mediana saltou de "
                    f"{g_antes['mediana']}% para {g_agora['mediana']}%")

    ea, eb = antes.get("escopo_da_lei") or {}, agora.get("escopo_da_lei") or {}
    if ea and not eb:
        problemas.append("o recorte da Lei 12.732 desapareceu")
    for campo in ("pct_acima_60_entre_tratados", "piso_sobre_diagnosticados",
                  "teto_sobre_diagnosticados", "pct_do_buraco_fora_do_escopo"):
        a, b = ea.get(campo), eb.get(campo)
        if a is not None and b is not None and abs(b - a) > TOLERANCIA_PP:
            problemas.append(f"escopo_da_lei.{campo} saltou de {a}% para {b}%")
    if ea.get("rotulo") and eb.get("rotulo") and ea["rotulo"] != eb["rotulo"]:
        problemas.append(f"o grupo da lei mudou de nome: {ea['rotulo']!r} -> {eb['rotulo']!r}")

    pa, pb = antes.get("municipal_pct_casos_cobertos"), agora.get("municipal_pct_casos_cobertos")
    if pa is not None and pb is not None and abs(pb - pa) > TOLERANCIA_PP:
        problemas.append(f"casos cobertos pelo piso de volume saltaram de {pa}% para {pb}%")

    sumidos = {l["rotulo"] for l in antes.get("por_estadiamento", [])} - \
              {l["rotulo"] for l in agora.get("por_estadiamento", [])}
    if sumidos:
        problemas.append(f"estadiamentos que sumiram: {sorted(sumidos)}")

    return problemas


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--anterior", required=True)
    p.add_argument("--atual", default="public/dashboards/fila-oncologica/data/resumo_fila.json")
    args = p.parse_args()

    anterior = Path(args.anterior)
    if not anterior.exists() or not anterior.stat().st_size:
        print("sem execução anterior para comparar; seguindo")
        return 0

    problemas = comparar(json.loads(anterior.read_text(encoding="utf-8")),
                         json.loads(Path(args.atual).read_text(encoding="utf-8")))
    if problemas:
        print("a saída mudou de um jeito implausível:", file=sys.stderr)
        for p_ in problemas:
            print(f"  - {p_}", file=sys.stderr)
        print("\nSe a mudança for real, confira na fonte e ajuste a tolerância.",
              file=sys.stderr)
        return 1
    print("variação dentro do esperado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
