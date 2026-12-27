"""Extrai o Painel-Oncologia: tempo entre diagnóstico e início do tratamento.

A Lei 12.732/2012 dá 60 dias entre o diagnóstico de câncer e o começo do
tratamento. Esta é a única fila do SUS medida nacionalmente, caso a caso, e
publicada com granularidade municipal. O painel classifica cada caso em até 30
dias, 31 a 60 dias, mais de 60, ou sem informação de tratamento.

Os recortes nacionais são por ano do tratamento, que é quando o caso sai da
fila; os geográficos são por ano do diagnóstico, que é quando o relógio da lei
começa a correr. A base não aceita filtro por diagnóstico nem por modalidade,
só por ano e por geografia, então todo cruzamento é de duas dimensões.

Uso:
    python pipelines/fila-oncologia/extrair_oncologia.py [--ano-inicial 2013]
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tabnet import Consulta, ErroDoTabnet, descobrir_esquema  # noqa: E402

PAINEL = ("dhdat", "PAINEL_ONCO/PAINEL_ONCOLOGIABR.def")
PAUSA = 4          # o TabNet barra consulta em sequência rápida
TEMPO = "Tempo Tratamento"

# Recortes que não dependem do ano: uma consulta cada, com todos os anos juntos.
CORTES_NACIONAIS = {
    "por_ano_tratamento": "Ano do tratamento",
    "por_estadiamento": "Estadiamento",
    "por_diagnostico": "Diagnóstico",
    "por_modalidade": "Modalidade Terapêutica",
    "por_faixa_etaria": "Faixa etária",
    # "Passou do prazo" junta quem esperou 61 dias com quem esperou um ano. A
    # versão detalhada abre a cauda e diz quanto de fato se espera.
    "por_tempo_detalhado": "Ano do tratamento",
    # A série e a tabela geográfica usavam anos de significados diferentes.
    # Esta consulta dá a série no mesmo ano da geografia, e torna as duas
    # comparáveis sem precisar explicar a diferença.
    "por_ano_diagnostico": "Ano do diagnóstico",
    # Onde a demora é produzida, que é a pergunta que residência não responde.
    "por_estabelecimento": "Estabelecimento de tratamento",
}

# Recortes que trocam a coluna padrão.
COLUNA_DE = {"por_tempo_detalhado": "Tempo Tratamento (detalhado)"}

# Recortes geográficos: uma consulta por ano, porque a tabela fica grande.
CORTES_GEOGRAFICOS = {
    "municipal": "Município da residência",
    "regiao_saude": "Região de Saude - residência",
    # O mesmo recorte pelo lado de quem trata. A diferença entre os dois é o
    # fluxo: região que trata muito menos do que diagnostica manda seus
    # pacientes para fora, e é essa travessia, não a capacidade local, que o
    # teste do CNES não conseguiu medir.
    "regiao_tratamento": "Região de Saude - tratamento",
}


def contar(csv_cru: str) -> int:
    """Linhas de dado, qualquer que seja o rótulo: ano, estadiamento, município."""
    linhas = [l for l in csv_cru.splitlines() if l.strip()]
    return sum(1 for l in linhas[1:] if ";" in l and not l.lower().startswith('"total'))


def salvar(destino: Path, nome: str, csv_cru: str, minimo: int = 1) -> None:
    n = contar(csv_cru)
    if n < minimo:
        raise ErroDoTabnet(f"{nome} voltou com {n} linhas; esperado ao menos {minimo}")
    (destino / f"{nome}.csv").write_text(csv_cru, encoding="utf-8")
    print(f"  {nome}: {n} linhas", flush=True)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ano-inicial", type=int, default=2013)
    p.add_argument("--saida", default="pipelines/fila-oncologia/bruto")
    args = p.parse_args()

    destino = Path(args.saida)
    destino.mkdir(parents=True, exist_ok=True)

    esquema = descobrir_esquema()
    print(f"falando com o TabNet por {esquema}", flush=True)
    painel = Consulta(*PAINEL, esquema)
    anos = [a for a in sorted(painel.anos_disponiveis()) if int(a) >= args.ano_inicial]
    print(f"anos de diagnóstico: {anos[0]} a {anos[-1]}", flush=True)

    print("\nrecortes nacionais", flush=True)
    for nome, linha in CORTES_NACIONAIS.items():
        coluna = COLUNA_DE.get(nome, TEMPO)
        salvar(destino, nome, painel.rodar(linha, coluna, "Casos", args.ano_inicial))
        time.sleep(PAUSA)

    for nome, linha in CORTES_GEOGRAFICOS.items():
        print(f"\n{nome}, ano a ano", flush=True)
        for ano in anos:
            salvar(destino, f"{nome}_{ano}",
                   painel.rodar(linha, TEMPO, "Casos", int(ano), int(ano)))
            time.sleep(PAUSA)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ErroDoTabnet as e:
        print(f"erro: {e}", file=sys.stderr)
        sys.exit(1)
