"""Capacidade instalada de radioterapia por região de saúde, do CNES.

O painel mostra que radioterapia passa do prazo seis vezes mais que cirurgia.
Isso é uma correlação com uma explicação plausível em cima: acelerador linear é
caro e concentrado. Para medir em vez de sugerir, é preciso a capacidade ao
lado da espera, na mesma unidade geográfica.

O CNES não publica acelerador linear no arquivo de equipamentos. Publica, no de
habilitações, quais estabelecimentos estão habilitados em oncologia e quais
deles têm radioterapia, que é a pergunta certa de qualquer forma: o que falta
numa região não é a máquina solta, é o serviço habilitado.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tabnet import Consulta, ErroDoTabnet, descobrir_esquema  # noqa: E402

CNES = ("tabcgi", "cnes/cnv/habbr.def")

# Medidas possíveis; o nome muda entre bases e o erro do TabNet lista as opções.
MEDIDAS = ("Estabelecimentos", "Qtd. Estabelecimentos", "Quantidade")


def extrair(destino: Path) -> int:
    esquema = descobrir_esquema()
    c = Consulta(*CNES, esquema)
    competencia = c.periodos_disponiveis()[0]
    print(f"competência: {competencia[1]}", flush=True)

    ultimo_erro = None
    for medida in MEDIDAS:
        try:
            csv = c.rodar("Região de Saúde (CIR)", "Habilitação", medida,
                          periodos_fixos=[competencia[0]])
        except ErroDoTabnet as e:
            ultimo_erro = e
            print(f"  medida {medida!r} não serve: {str(e)[:120]}", flush=True)
            continue
        destino.mkdir(parents=True, exist_ok=True)
        alvo = destino / "cnes_habilitacao_regiao.csv"
        alvo.write_text(csv, encoding="utf-8")
        linhas = csv.count("\n")
        print(f"  {alvo.name}: {linhas} linhas, medida {medida!r}, "
              f"competência {competencia[1]}", flush=True)
        (destino / "cnes_competencia.txt").write_text(competencia[1], encoding="utf-8")
        return 0

    print(f"nenhuma medida serviu; último erro: {ultimo_erro}", flush=True)
    return 1


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--destino", default=str(Path(__file__).parent / "bruto"))
    return extrair(Path(p.parse_args().destino))


if __name__ == "__main__":
    sys.exit(main())
