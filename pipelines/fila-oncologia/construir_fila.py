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


def ler(caminho: Path) -> tuple[list[str], list[tuple[str, dict[str, int]]]]:
    """Devolve as colunas de faixa e as linhas, cada uma com seu rótulo."""
    linhas = caminho.read_text(encoding="utf-8").splitlines()
    leitor = list(csv.reader(linhas, delimiter=";"))
    cabecalho = [c.strip() for c in leitor[0]]
    faixas = [c for c in cabecalho[1:] if c and not c.lower().startswith("total")]
    inesperadas = set(faixas) - FAIXAS_ESPERADAS
    ausentes = FAIXAS_ESPERADAS - set(faixas)
    if inesperadas or ausentes:
        raise SystemExit(
            f"{caminho.name}: as faixas de tempo mudaram. "
            f"Novas: {sorted(inesperadas) or 'nenhuma'}. "
            f"Sumiram: {sorted(ausentes) or 'nenhuma'}. "
            "Atualize FAIXAS_ESPERADAS depois de conferir o que o DATASUS mudou.")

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


def separar_codigo(rotulo: str) -> tuple[str, str]:
    m = re.match(r"^(\d{4,6})\s+(.*)$", rotulo)
    return (m.group(1), m.group(2)) if m else ("", rotulo)


def construir(entrada: Path, saida: Path) -> dict:
    saida.mkdir(parents=True, exist_ok=True)
    resumo: dict = {"fonte": FONTE, "extraido_em": date.today().isoformat()}

    # --- séries nacionais por recorte ---
    for nome in ("por_ano_tratamento", "por_estadiamento", "por_diagnostico",
                 "por_modalidade", "por_faixa_etaria"):
        arquivo = entrada / f"{nome}.csv"
        if not arquivo.exists():
            continue
        _, linhas = ler(arquivo)
        resumo[nome] = [{"rotulo": r, **metricas(v)} for r, v in linhas]

    # --- geografia, ano a ano ---
    for nivel, rotulo_col in (("municipal", "municipio"), ("regiao_saude", "regiao_saude")):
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
        if elegiveis:
            resumo[f"{nivel}_mediana_pct_acima_60"] = round(
                st.median([r["pct_acima_60"] for r in elegiveis]), 2)
            resumo[f"{nivel}_piores"] = [
                {k: r[k] for k in ("codigo", rotulo_col, "uf", "tratados", "pct_acima_60")}
                for r in elegiveis[:15]]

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
