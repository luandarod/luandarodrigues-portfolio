"""Testes do que o painel da fila publica, sobre amostras do TabNet.

O cliente do TabNet aqui é cópia vendorizada: a origem fica no repositório
atlas-vacinacao-sarampo-brasil. Um dos testes falha quando as duas divergem,
para que uma correção feita lá não se perca aqui.
"""
from __future__ import annotations

import hashlib
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path

PIPELINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PIPELINE))

from construir_fila import inteiro, ler, metricas, separar_codigo  # noqa: E402
from tabnet import MOTORES, Consulta, LeitorDeFormulario  # noqa: E402

AMOSTRAS = Path(__file__).parent / "amostras"
RAIZ = PIPELINE.parent.parent
CANONICO = ("https://raw.githubusercontent.com/luandarod/"
            "atlas-vacinacao-sarampo-brasil/main/scripts/tabnet.py")


class TestCopiaVendorizada(unittest.TestCase):
    def test_nao_divergiu_da_origem(self):
        local = (PIPELINE / "tabnet.py").read_bytes()
        try:
            with urllib.request.urlopen(CANONICO, timeout=20) as r:
                origem = r.read()
        except (urllib.error.URLError, TimeoutError) as e:
            self.skipTest(f"sem rede para conferir a origem: {e}")
        self.assertEqual(
            hashlib.sha256(local).hexdigest(),
            hashlib.sha256(origem).hexdigest(),
            "tabnet.py divergiu da cópia canônica; traga a correção de lá")


class TestLeituraDoPainel(unittest.TestCase):
    def test_le_faixas_de_tempo_e_ignora_total(self):
        faixas, linhas = ler(AMOSTRAS / "tabela_municipal_oncologia.csv")
        self.assertEqual(faixas, ["Até 30 dias", "31 - 60 dias", "Mais de 60",
                                  "Sem informação de tratamento"])
        self.assertEqual(len(linhas), 3)

    def test_rotulo_nao_geografico_tambem_e_lido(self):
        _, linhas = ler(AMOSTRAS / "tabela_rotulo_nao_geografico.csv")
        self.assertEqual(linhas[0][0], "2023")

    def test_separa_codigo_de_nome(self):
        self.assertEqual(separar_codigo("110001 ALTA FLORESTA"), ("110001", "ALTA FLORESTA"))
        self.assertEqual(separar_codigo("11001 Vale do Jamari"), ("11001", "Vale do Jamari"))
        self.assertEqual(separar_codigo("MUNICIPIO IGNORADO - RO")[0], "")

    def test_inteiro_aceita_separador_brasileiro_e_ausencia(self):
        self.assertEqual(inteiro("2.445.631"), 2445631)
        self.assertEqual(inteiro("-"), 0)


class TestMetricas(unittest.TestCase):
    """A conta que sustenta a página: proporção sobre tratados, nunca sobre o total."""

    def test_proporcao_exclui_quem_nao_tem_tratamento(self):
        m = metricas({"Até 30 dias": 12, "31 - 60 dias": 8,
                      "Mais de 60": 20, "Sem informação de tratamento": 15})
        self.assertEqual(m["tratados"], 40)
        self.assertEqual(m["total"], 55)
        self.assertEqual(m["pct_acima_60"], 50.0)

    def test_mede_o_buraco_de_registro(self):
        m = metricas({"Até 30 dias": 1, "Sem informação de tratamento": 3})
        self.assertEqual(m["pct_sem_informacao"], 75.0)

    def test_sem_tratado_nao_inventa_proporcao(self):
        m = metricas({"Sem informação de tratamento": 7})
        self.assertIsNone(m["pct_acima_60"])
        self.assertEqual(m["pct_sem_informacao"], 100.0)

    def test_faixa_ausente_conta_como_zero(self):
        m = metricas({"Até 30 dias": 10})
        self.assertEqual(m["mais_de_60"], 0)
        self.assertEqual(m["pct_acima_60"], 0.0)


class TestCampoDePeriodoDoPainel(unittest.TestCase):
    def test_painel_oncologia_nomeia_o_periodo_por_diagnostico(self):
        form = LeitorDeFormulario()
        form.feed((AMOSTRAS / "formulario_tabnet.html").read_text(encoding="utf-8"))
        form.close()
        consulta = Consulta.__new__(Consulta)
        consulta.motor = MOTORES["dhdat"]
        consulta.definicao = "amostra"
        consulta.form = form
        self.assertEqual(consulta.campo_periodo, "PAno do diagnóstico")


if __name__ == "__main__":
    unittest.main()


class TestGuardaDeFaixas(unittest.TestCase):
    """Faixa renomeada tem que estourar, não virar zero."""

    def test_faixa_renomeada_interrompe(self):
        import tempfile
        conteudo = (AMOSTRAS / "tabela_municipal_oncologia.csv").read_text(encoding="utf-8")
        conteudo = conteudo.replace("Mais de 60", "Acima de 60 dias")
        with tempfile.TemporaryDirectory() as d:
            alvo = Path(d) / "renomeada.csv"
            alvo.write_text(conteudo, encoding="utf-8")
            with self.assertRaises(SystemExit) as ctx:
                ler(alvo)
        self.assertIn("faixas de tempo mudaram", str(ctx.exception))


class TestConferirRegressao(unittest.TestCase):
    def setUp(self):
        from conferir_regressao import comparar
        self.comparar = comparar
        self.antes = {
            "municipal_unidades": 5603,
            "por_ano_tratamento": [{"rotulo": "2023", "pct_acima_60": 42.7, "tratados": 342563}],
            "por_estadiamento": [{"rotulo": "1"}, {"rotulo": "2"}],
        }

    def test_aceita_variacao_normal(self):
        agora = {
            "municipal_unidades": 5605,
            "por_ano_tratamento": [{"rotulo": "2023", "pct_acima_60": 43.9, "tratados": 345000}],
            "por_estadiamento": [{"rotulo": "1"}, {"rotulo": "2"}],
        }
        self.assertEqual(self.comparar(self.antes, agora), [])

    def test_pega_melhora_implausivel(self):
        agora = dict(self.antes,
                     por_ano_tratamento=[{"rotulo": "2023", "pct_acima_60": 8.0,
                                          "tratados": 342563}])
        self.assertTrue(any("saltou" in p for p in self.comparar(self.antes, agora)))

    def test_pega_perda_de_municipios(self):
        agora = dict(self.antes, municipal_unidades=4000)
        self.assertTrue(any("municipal_unidades" in p for p in self.comparar(self.antes, agora)))

    def test_pega_estadiamento_que_sumiu(self):
        agora = dict(self.antes, por_estadiamento=[{"rotulo": "1"}])
        self.assertTrue(any("sumiram" in p for p in self.comparar(self.antes, agora)))


class TestCobertura(unittest.TestCase):
    """Os limites publicados na caixa de método."""

    def setUp(self):
        from construir_fila import cobertura
        self.cobertura = cobertura
        self.serie = [{"tratados": 60, "mais_de_60": 30},
                      {"tratados": 40, "mais_de_60": 10}]

    def test_limites_cercam_o_publicado(self):
        c = self.cobertura(self.serie, sem_registro=100)
        # 40 acima de 60, entre 100 tratados e 200 diagnosticados
        self.assertEqual(c["pct_acima_60_entre_tratados"], 40.0)
        self.assertEqual(c["piso_sobre_diagnosticados"], 20.0)
        self.assertEqual(c["teto_sobre_diagnosticados"], 70.0)
        self.assertLessEqual(c["piso_sobre_diagnosticados"], c["pct_acima_60_entre_tratados"])
        self.assertGreaterEqual(c["teto_sobre_diagnosticados"], c["pct_acima_60_entre_tratados"])

    def test_sem_buraco_os_limites_se_encontram(self):
        c = self.cobertura(self.serie, sem_registro=0)
        self.assertEqual(c["piso_sobre_diagnosticados"], c["teto_sobre_diagnosticados"])
        self.assertEqual(c["pct_sem_registro"], 0.0)

    def test_serie_vazia_nao_inventa_conta(self):
        self.assertEqual(self.cobertura([], sem_registro=10), {})


class TestSemRegistroForaDaSerie(unittest.TestCase):
    def test_nao_vira_ano(self):
        """A linha 'Sem informação de tratamento' não pode virar um período."""
        import json
        resumo = json.loads((RAIZ / "public/dashboards/fila-oncologica/data/resumo_fila.json")
                            .read_text(encoding="utf-8"))
        rotulos = [l["rotulo"] for l in resumo["por_ano_tratamento"]]
        self.assertTrue(all(r.isdigit() and len(r) == 4 for r in rotulos), rotulos)
        self.assertGreater(resumo["cobertura"]["sem_registro"], 0)


class TestEscopoDaLei(unittest.TestCase):
    """O recorte da Lei 12.732, que muda o número principal."""

    def setUp(self):
        from construir_fila import escopo_da_lei
        self.fn = escopo_da_lei
        self.grupos = [
            {"rotulo": "Neoplasias Malignas (Lei no 12.732/12)", "tratados": 1000,
             "mais_de_60": 500, "sem_informacao": 400, "pct_acima_60": 50.0},
            {"rotulo": "Neoplasias in situ", "tratados": 100,
             "mais_de_60": 10, "sem_informacao": 600, "pct_acima_60": 10.0},
        ]

    def test_separa_o_grupo_da_lei(self):
        e = self.fn(self.grupos)
        self.assertEqual(e["tratados"], 1000)
        self.assertEqual(e["pct_acima_60_entre_tratados"], 50.0)
        self.assertEqual(e["piso_sobre_diagnosticados"], 35.7)   # 500/1400
        self.assertEqual(e["teto_sobre_diagnosticados"], 64.3)   # 900/1400
        self.assertEqual(e["pct_do_buraco_fora_do_escopo"], 60.0)  # 600/1000

    def test_limites_cercam_o_publicado(self):
        e = self.fn(self.grupos)
        self.assertLessEqual(e["piso_sobre_diagnosticados"], e["pct_acima_60_entre_tratados"])
        self.assertGreaterEqual(e["teto_sobre_diagnosticados"], e["pct_acima_60_entre_tratados"])

    def test_classificacao_mudada_interrompe(self):
        """Se o DATASUS renomear o grupo da lei, nada pode ser publicado em silêncio."""
        sem_lei = [dict(g, rotulo=g["rotulo"].replace("Lei no", "Norma")) for g in self.grupos]
        with self.assertRaises(SystemExit) as ctx:
            self.fn(sem_lei)
        self.assertIn("Lei 12.732", str(ctx.exception))

    def test_dois_grupos_da_lei_interrompe(self):
        with self.assertRaises(SystemExit):
            self.fn(self.grupos + [dict(self.grupos[0], rotulo="Outra Lei no 12.732")])


class TestCauda(unittest.TestCase):
    """A cauda da espera, que é o achado de que atraso não é quase-prazo."""

    def setUp(self):
        from construir_fila import cauda, ALEM_DO_PRAZO
        self.fn, self.faixas = cauda, ALEM_DO_PRAZO
        self.linhas = [("2024", {**{f: 100 for f in ALEM_DO_PRAZO},
                                 "1 a 10 dias": 400, "-30 dias a -1 dia": 50,
                                 "Sem informação de tratamento": 999})]

    def test_percentuais_sobre_os_atrasados(self):
        c = self.fn(list(self.faixas), self.linhas)
        self.assertEqual(c["atrasados"], 600)
        self.assertEqual(c["pct_dos_atrasados_acima_de_120"], round(100 * 400 / 600, 1))
        self.assertEqual(c["pct_dos_atrasados_acima_de_um_ano"], round(100 * 200 / 600, 1))
        self.assertEqual(c["faixas"][-1]["acumulado"], 100.0)

    def test_sem_informacao_fora_dos_tratados(self):
        c = self.fn(list(self.faixas), self.linhas)
        self.assertEqual(c["tratados"], 600 + 400 + 50)

    def test_antes_do_laudo_e_contado(self):
        c = self.fn(list(self.faixas), self.linhas)
        self.assertEqual(c["antes_do_laudo"], 50)

    def test_faixa_renomeada_interrompe(self):
        ruim = [("2024", {f: 100 for f in list(self.faixas)[:-1]})]
        with self.assertRaises(SystemExit):
            self.fn(list(self.faixas), ruim)


class TestIntervaloPorAno(unittest.TestCase):
    def test_piso_e_teto_cercam_o_publicado(self):
        from construir_fila import intervalo_por_ano
        serie = [{"rotulo": "2019", "pct_acima_60": 40.0, "mais_de_60": 400,
                  "sem_informacao": 1000, "tratados": 1000, "total": 2000}]
        linha = intervalo_por_ano(serie)[0]
        self.assertEqual(linha["piso"], 20.0)
        self.assertEqual(linha["teto"], 70.0)
        self.assertEqual(linha["pct_sem_registro"], 50.0)
        # a largura da faixa é a propria parcela sem registro
        self.assertAlmostEqual(linha["teto"] - linha["piso"], linha["pct_sem_registro"], places=1)


class TestServicos(unittest.TestCase):
    def test_piso_de_volume_e_ordenacao(self):
        from construir_fila import servicos, MINIMO_SERVICO, ATE30, DE31A60, MAIS60, SEMINFO
        linhas = [
            ("111-LENTO", {ATE30: 100, DE31A60: 100, MAIS60: 800, SEMINFO: 0}),
            ("222-RAPIDO", {ATE30: 900, DE31A60: 50, MAIS60: 50, SEMINFO: 0}),
            ("333-PEQUENO", {ATE30: 1, DE31A60: 1, MAIS60: 1, SEMINFO: 0}),
        ]
        sv = servicos(linhas)
        self.assertEqual(sv["unidades"], 2)
        self.assertEqual(sv["minimo_casos"], MINIMO_SERVICO)
        self.assertEqual(sv["piores"][0]["servico"], "LENTO")
        self.assertEqual(sv["piores"][0]["codigo"], "111")


class TestCapacidade(unittest.TestCase):
    """O teste de capacidade instalada, inclusive quando ele não confirma nada."""

    def setUp(self):
        import tempfile
        self.dir = tempfile.TemporaryDirectory()
        self.cnes = Path(self.dir.name) / "cnes.csv"
        self.cnes.write_text(
            "titulo\n"
            "Região;.1704-SERV. ISOLADO DE RADIOTERAPIA;.1706-UNACON;.1714-HOSPITAL GERAL;"
            "a;b;c;d;e;f;g\n"
            "11001 Com radio;2;1;0;0;0;0;0;0;0;0\n"
            "11002 Só unacon;0;1;0;0;0;0;0;0;0;0\n"
            "11003 Nada;0;0;0;0;0;0;0;0;0;0\n",
            encoding="utf-8")

    def tearDown(self):
        self.dir.cleanup()

    def registros(self, n=60):
        return [{"codigo": ["11001", "11002", "11003"][i % 3], "ano_diagnostico": "2023",
                 "tratados": 500, "pct_acima_60": 40.0 + i % 5} for i in range(n)]

    def test_poucas_regioes_nao_viram_conclusao(self):
        from construir_fila import capacidade
        self.assertEqual(capacidade(self.cnes, self.registros(9), "2023"), {})

    def test_agrupa_por_habilitacao(self):
        from construir_fila import capacidade
        c = capacidade(self.cnes, self.registros(60), "2023")
        self.assertEqual(c["regioes"], 60)
        self.assertEqual([g["rotulo"] for g in c["grupos"]],
                         ["Nenhuma habilitação de oncologia",
                          "Oncologia sem radioterapia", "Com radioterapia"])
        self.assertIsNotNone(c["correlacao"])

    def test_codificacao_mudada_interrompe(self):
        from construir_fila import capacidade
        self.cnes.write_text(
            "titulo\nRegião;.9999-OUTRA COISA;b;c;d;e;f;g;h;i;j;k\n11001 X;1;0;0;0;0;0;0;0;0;0;0\n",
            encoding="utf-8")
        with self.assertRaises(SystemExit) as ctx:
            capacidade(self.cnes, self.registros(60), "2023")
        self.assertIn("radioterapia", str(ctx.exception))


class TestFluxo(unittest.TestCase):
    """A travessia entre região de residência e região de tratamento."""

    def residencia(self, n=80):
        return [{"codigo": f"{1000+i}", "regiao_saude": f"R{i}", "uf": "XX",
                 "ano_diagnostico": "2023", "tratados": 200,
                 "pct_acima_60": 40.0 + (i % 10)} for i in range(n)]

    def tratamento(self, n=80):
        # metade não trata ninguém em casa; a outra metade trata o dobro
        return [{"codigo": f"{1000+i}", "ano_diagnostico": "2023",
                 "tratados": 0 if i % 2 else 400} for i in range(n)]

    def test_razao_e_classificacao(self):
        from construir_fila import fluxo
        f = fluxo(self.residencia(), self.tratamento(), "2023")
        self.assertEqual(f["regioes"], 80)
        self.assertEqual(f["dependentes"], 40)       # os que tratam zero
        self.assertEqual(f["autossuficientes"], 40)  # os que tratam o dobro
        self.assertEqual(len(f["quartis"]), 4)

    def test_poucas_regioes_nao_viram_conclusao(self):
        from construir_fila import fluxo
        self.assertEqual(fluxo(self.residencia(10), self.tratamento(10), "2023"), {})

    def test_ano_diferente_nao_entra(self):
        from construir_fila import fluxo
        self.assertEqual(fluxo(self.residencia(), self.tratamento(), "2099"), {})

    def test_polos_vem_ordenados_por_autossuficiencia(self):
        from construir_fila import fluxo
        f = fluxo(self.residencia(), self.tratamento(), "2023")
        self.assertGreaterEqual(f["polos"][0]["autossuficiencia"],
                                f["polos"][-1]["autossuficiencia"])
        self.assertLessEqual(f["mais_dependentes"][0]["autossuficiencia"],
                             f["mais_dependentes"][-1]["autossuficiencia"])
