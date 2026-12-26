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

    print(f"\ncampo de período: {painel.campo_periodo}", flush=True)
    anos = painel.anos_disponiveis()
    print(f"  cobre {anos[-1]} a {anos[0]} ({len(anos)} anos)", flush=True)

    # Os campos de seleção são o que permite restringir a consulta sem baixar
    # tudo e filtrar depois. Preciso do nome exato de cada um e do texto exato
    # de cada opção, porque é assim que o TabNet os identifica.
    for eixo in ("Linha", "Coluna"):
        print(f"\nopções de {eixo}:", flush=True)
        for _, texto in painel.form.selects.get(eixo, []):
            print(f"    {texto.strip()!r}", flush=True)

    print("\ncampos de seleção disponíveis:", flush=True)
    for campo, opcoes in sorted(painel.form.selects.items()):
        if not campo.startswith("S") or campo.startswith("Sel") or campo == painel.campo_periodo:
            continue
        rotulo = campo[1:].replace("_", " ")
        # Município tem 5.599 opções e estoura o log do Actions, que trunca o
        # passo inteiro e esconde justamente os campos pequenos que interessam.
        if len(opcoes) > 40:
            print(f"\n  [{campo}] {rotulo}  ({len(opcoes)} opções, lista omitida)", flush=True)
            continue
        print(f"\n  [{campo}] {rotulo}  ({len(opcoes)} opções)", flush=True)
        for _, texto in opcoes:
            print(f"      {texto.strip()!r}", flush=True)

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
