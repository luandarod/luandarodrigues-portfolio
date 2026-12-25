"""Mede a cobertura do Painel-Oncologia antes de desenhar a série.

A base registra o tempo entre diagnóstico e início do tratamento oncológico,
criada pela Lei 12.732/2012, que fixa o prazo de 60 dias. Mas ela é alimentada
com atraso, e um painel que mostra 2026 quase vazio como se fosse queda de
demanda mente. Esta sondagem responde duas coisas antes de qualquer gráfico:
quais anos têm volume de verdade e como os tempos são classificados.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tabnet import Consulta, ErroDoTabnet, descobrir_esquema  # noqa: E402

PAINEL = ("dhdat", "PAINEL_ONCO/PAINEL_ONCOLOGIABR.def")


def main() -> int:
    esquema = descobrir_esquema()
    print(f"falando com o TabNet por {esquema}", flush=True)
    painel = Consulta(*PAINEL, esquema)

    print("\ncampos de período disponíveis:", flush=True)
    for campo in painel.form.selects:
        if "ano" in campo.lower():
            anos = sorted({t for _, t in painel.form.selects[campo] if t.strip().isdigit()})
            print(f"  {campo}: {anos[0]} a {anos[-1]} ({len(anos)} anos)", flush=True)

    # Uma consulta só responde tudo: anos nas linhas, faixas de tempo nas colunas.
    csv_cru = painel.rodar("Ano do tratamento", "Tempo Tratamento", "Casos",
                           ano_inicial=2013)
    print("\nano do tratamento x faixa de tempo:\n", flush=True)
    for linha in csv_cru.splitlines()[:20]:
        print("  " + linha, flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ErroDoTabnet as e:
        print(f"erro: {e}", file=sys.stderr)
        sys.exit(1)
