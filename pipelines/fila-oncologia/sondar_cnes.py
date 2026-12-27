"""Procura no CNES os equipamentos de radioterapia por município.

O painel afirma que radioterapia é o gargalo porque ela passa do prazo 6,2
vezes mais que cirurgia. Isso é correlação com uma história plausível em cima.
Para medir em vez de sugerir, é preciso a capacidade instalada: acelerador
linear por região de saúde, contra a espera daquela região.

Esta sondagem descobre o que o TabNet do CNES oferece: o nome do arquivo, o
campo de período, o que serve de linha e de coluna, e os códigos de
equipamento, que é o que não dá para adivinhar.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tabnet import Consulta, ErroDoTabnet, descobrir_esquema  # noqa: E402

# O CNES roda no motor clássico (deftohtm/tabcgi), não no do Painel-Oncologia.
# Equipamentos tem arquivo próprio; se o nome tiver mudado, a sonda diz.
# Nomes lidos do próprio portal do DATASUS, não adivinhados: o seletor de
# abrangência monta o endereço com estes prefixos.
#   equipobr  equipamentos (não tem radioterapia)
#   habbr     habilitações, onde ficam UNACON e CACON
#   servc2br  serviço/classificação de março de 2008 em diante
CANDIDATOS = [
    ("tabcgi", "cnes/cnv/habbr.def"),
    ("tabcgi", "cnes/cnv/servc2br.def"),
    ("tabcgi", "cnes/cnv/equipobr.def"),
]


def sondar(motor: str, arquivo: str, esquema: str) -> bool:
    print(f"\n{'=' * 62}\n{arquivo}", flush=True)
    try:
        c = Consulta(motor, arquivo, esquema)
    except ErroDoTabnet as e:
        print(f"  não abriu: {e}", flush=True)
        return False

    try:
        print(f"  campo de período: {c.campo_periodo}", flush=True)
        periodos = c.anos_disponiveis()
        print(f"  períodos: {periodos[0]} ... {periodos[-1]} ({len(periodos)})", flush=True)
    except Exception as e:
        print(f"  período indefinido: {e}", flush=True)

    try:
        print(f"  competência mais recente: {c.periodos_disponiveis()[0]}", flush=True)
    except Exception as e:
        print(f"  competências indefinidas: {e}", flush=True)

    for eixo in ("Linha", "Coluna"):
        opcoes = c.form.selects.get(eixo, [])
        print(f"\n  opções de {eixo} ({len(opcoes)}):", flush=True)
        for _, texto in opcoes:
            print(f"      {texto.strip()!r}", flush=True)

    print("\n  campos de seleção:", flush=True)
    try:
        periodo = c.campo_periodo
    except ErroDoTabnet:
        periodo = None
    for campo, opcoes in sorted(c.form.selects.items()):
        if not campo.startswith("S") or campo == periodo:
            continue
        rotulo = campo[1:].replace("_", " ")
        # Só interessa o campo que separa tipo de equipamento; município tem
        # milhares de opções e estoura o log do Actions.
        interessa = any(t in rotulo.lower() for t in ("equip", "tipo", "sus", "uso"))
        if not interessa or len(opcoes) > 60:
            print(f"    [{campo}] {rotulo} ({len(opcoes)} opções, lista omitida)", flush=True)
            continue
        print(f"    [{campo}] {rotulo} ({len(opcoes)} opções)", flush=True)
        for _, texto in opcoes:
            print(f"        {texto.strip()!r}", flush=True)
    return True


def catalogar(motor: str, arquivo: str, esquema: str) -> dict:
    """Guarda o que a sonda achou num arquivo, em vez de só no log.

    O visualizador de log do Actions corta passos longos, e o campo de
    equipamento tem mais opções do que cabe lá. Commitando o catálogo, a
    próxima pessoa lê com um git pull.
    """
    c = Consulta(motor, arquivo, esquema)
    try:
        periodo = c.campo_periodo
    except ErroDoTabnet:
        periodo = None
    return {
        "arquivo": arquivo,
        "campo_periodo": periodo,
        "competencias": c.periodos_disponiveis()[:6] if periodo else [],
        "linhas": [t.strip() for _, t in c.form.selects.get("Linha", [])],
        "colunas": [t.strip() for _, t in c.form.selects.get("Coluna", [])],
        "selecoes": {
            campo: [t.strip() for _, t in opcoes]
            for campo, opcoes in sorted(c.form.selects.items())
            if campo.startswith("S") and campo != periodo and len(opcoes) <= 400
        },
        "selecoes_grandes": {
            campo: len(opcoes)
            for campo, opcoes in sorted(c.form.selects.items())
            if campo.startswith("S") and len(opcoes) > 400
        },
    }


def main() -> int:
    esquema = descobrir_esquema()
    print(f"falando com o TabNet por {esquema}", flush=True)
    catalogos = {}
    for motor, arquivo in CANDIDATOS:
        try:
            catalogos[arquivo] = catalogar(motor, arquivo, esquema)
            print(f"  catalogado: {arquivo}", flush=True)
        except Exception as e:
            print(f"  {arquivo} não abriu: {e}", flush=True)
    if not catalogos:
        print("\nnenhum dos arquivos candidatos abriu; o CNES mudou de caminho", flush=True)
        return 1
    destino = Path(__file__).parent / "bruto" / "cnes_campos.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(catalogos, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"\ncatálogo de {len(catalogos)} arquivos salvo em {destino.name}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
