"""Testes do projetos.py. Rodar: python -m unittest discover -s testes"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import projetos as pj  # noqa: E402


class Numeros(unittest.TestCase):
    def test_mesmo_numero_e_arredondamento(self):
        self.assertTrue(pj.numero_existe("95,3", "%", [95.3]))
        self.assertTrue(pj.numero_existe("95,3", "%", [95.2842]))
        self.assertTrue(pj.numero_existe("4.278.888", " reclamações", [4278888]))

    def test_fracao_so_vira_porcentagem_com_sinal(self):
        self.assertTrue(pj.numero_existe("50", "%", [0.5]))
        self.assertFalse(pj.numero_existe("50", " pedidos", [0.5]))

    def test_milhao_precisa_do_valor_certo(self):
        self.assertTrue(pj.numero_existe("4,28", " mi de registros", [4278888]))
        self.assertFalse(pj.numero_existe("4,28", " mil de registros", [4278888]))

    def test_milhao_nao_aceita_coeficiente_solto(self):
        self.assertFalse(pj.numero_existe("4,28", " mi de registros", [4.28]))

    def test_milhao_escrito_na_fonte(self):
        base = list(pj.valores({"curto": "4,28 mi"}))
        self.assertTrue(pj.numero_existe("4,28", " mi de registros", base))

    def test_sinal_negativo(self):
        self.assertEqual(pj.numeros_sem_fonte("-12,5% dos clientes", [12.5]), ["-12,5"])
        self.assertEqual(pj.numeros_sem_fonte("-12,5% dos clientes", [-12.5]), [])
        self.assertEqual(pj.numeros_sem_fonte("−0,8% ao ano", list(pj.valores({"t": "-0,8"}))), [])

    def test_hifen_de_faixa_nao_e_negativo(self):
        self.assertEqual(pj.numeros_sem_fonte("de 2016-2026", [2016, 2026]), [])

    def test_porcentagem_escrita_nao_vira_x100(self):
        self.assertFalse(pj.numero_existe("50", "%", list(pj.valores({"taxa": "0,5%"}))))
        self.assertTrue(pj.numero_existe("0,5", "%", list(pj.valores({"taxa": "0,5%"}))))

    def test_numero_inventado(self):
        self.assertEqual(pj.numeros_sem_fonte("12,5% dos clientes", [12.4]), ["12,5"])


class Links(unittest.TestCase):
    def test_recusa_javascript(self):
        with self.assertRaises(SystemExit):
            pj.url_segura("javascript:alert(1)")

    def test_aceita_https(self):
        self.assertEqual(pj.url_segura("https://github.com/CarvalhoO3/x"), "https://github.com/CarvalhoO3/x")

    def test_escapa_texto(self):
        p = {"titulo": "<script>x</script>", "categoria": "Economia", "frase": "a&b", "destaques": [],
             "github": "https://github.com/CarvalhoO3/x", "tecnologias": ["SQL"]}
        h = pj.cartao_lista(p)
        self.assertNotIn("<script>", h)
        self.assertIn("&lt;script&gt;", h)


class Publicar(unittest.TestCase):
    """Usa cópias temporárias: nunca grava no projetos.json nem no index.html de verdade."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        (t / "index.html").write_text(f"x {pj.MARCA_INI}\n{pj.MARCA_FIM} y", encoding="utf-8")
        self.originais = (pj.JSON, pj.INDEX)
        pj.JSON, pj.INDEX = t / "projetos.json", t / "index.html"

    def tearDown(self):
        pj.JSON, pj.INDEX = self.originais
        self.tmp.cleanup()

    def test_com_fonte_publica(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x" / "resultados").mkdir(parents=True)
            (Path(d) / "x" / "resultados" / "numeros.json").write_text(json.dumps({"a": 10.0}), encoding="utf-8")
            dados = {"projetos": [{"slug": "x", "titulo": "T", "frase": "F", "tecnologias": ["SQL"],
                                   "github": "https://github.com/CarvalhoO3/x", "em_breve": True,
                                   "destaques": [{"numero": "10%", "texto": "de algo"}]}]}
            pj.publicar(dados, "x", Path(d))
            self.assertFalse(dados["projetos"][0]["em_breve"])
            self.assertIn('class="item"', pj.INDEX.read_text(encoding="utf-8"))
    def test_sem_numeros_json_nao_publica(self):
        with tempfile.TemporaryDirectory() as d:
            dados = {"projetos": [{"slug": "x", "titulo": "T", "frase": "F", "tecnologias": ["SQL"],
                                   "github": "https://github.com/CarvalhoO3/x", "em_breve": True,
                                   "destaques": [{"numero": "10%", "texto": "de algo"}]}]}
            with self.assertRaises(SystemExit):
                pj.publicar(dados, "x", Path(d))
            self.assertTrue(dados["projetos"][0]["em_breve"])

    def test_numero_sem_fonte_nao_publica(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x" / "resultados").mkdir(parents=True)
            (Path(d) / "x" / "resultados" / "numeros.json").write_text(json.dumps({"a": 12.0}), encoding="utf-8")
            dados = {"projetos": [{"slug": "x", "titulo": "T", "frase": "F", "tecnologias": ["SQL"],
                                   "github": "https://github.com/CarvalhoO3/x", "em_breve": True,
                                   "destaques": [{"numero": "10%", "texto": "de algo"}]}]}
            with self.assertRaises(SystemExit):
                pj.publicar(dados, "x", Path(d))
            self.assertTrue(dados["projetos"][0]["em_breve"])


    def test_link_ruim_nao_muda_nada(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x" / "resultados").mkdir(parents=True)
            (Path(d) / "x" / "resultados" / "numeros.json").write_text(json.dumps({"a": 10.0}), encoding="utf-8")
            pj.JSON.write_text("{}", encoding="utf-8")
            antes = pj.INDEX.read_text(encoding="utf-8")
            dados = {"projetos": [{"slug": "x", "titulo": "T", "frase": "F", "tecnologias": ["SQL"],
                                   "github": "javascript:alert(1)", "em_breve": True,
                                   "destaques": [{"numero": "10%", "texto": "de algo"}]}]}
            with self.assertRaises(SystemExit):
                pj.publicar(dados, "x", Path(d))
            self.assertTrue(dados["projetos"][0]["em_breve"])
            self.assertEqual(pj.JSON.read_text(encoding="utf-8"), "{}")
            self.assertEqual(pj.INDEX.read_text(encoding="utf-8"), antes)


    def test_falha_ao_gravar_json_volta_a_pagina(self):
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x" / "resultados").mkdir(parents=True)
            (Path(d) / "x" / "resultados" / "numeros.json").write_text(json.dumps({"a": 10.0}), encoding="utf-8")
            antes = pj.INDEX.read_text(encoding="utf-8")
            dados = {"projetos": [{"slug": "x", "titulo": "T", "frase": "F", "tecnologias": ["SQL"],
                                   "github": "https://github.com/CarvalhoO3/x", "em_breve": True,
                                   "destaques": [{"numero": "10%", "texto": "de algo"}]}]}
            with mock.patch.object(pj, "salvar_json", side_effect=OSError("disco cheio")):
                with self.assertRaises(OSError):
                    pj.publicar(dados, "x", Path(d))
            self.assertTrue(dados["projetos"][0]["em_breve"])
            self.assertEqual(pj.INDEX.read_text(encoding="utf-8"), antes)


    def test_forcar_tira_painel_que_sumiu(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "x").mkdir()
            dados = {"projetos": [{"slug": "x", "titulo": "T", "painel": "https://exemplo.github.io/x/painel.html"}]}
            pj.preencher(dados, "x", Path(d), forcar=True)
            self.assertEqual(dados["projetos"][0]["painel"], "")


class Destaques(unittest.TestCase):
    def test_rascunho_so_com_numero_da_base(self):
        desc = "Análise de 4.278.888 reclamações finalizadas. As empresas responderam 95,3% das reclamações, em 6,2 dias."
        achados, rascunho = pj.destaques_de({}, desc, [4278888, 95.3])
        self.assertTrue(rascunho)
        self.assertEqual([a["numero"] for a in achados], ["4.278.888", "95,3%"])

    def test_rascunho_guarda_o_mi(self):
        achados, _ = pj.destaques_de({}, "Foram 4,28 mi de registros analisados.", [4278888])
        self.assertEqual(achados, [{"numero": "4,28 mi", "texto": "de registros analisados"}])

    def test_lista_pronta_tem_prioridade(self):
        pronta = {"destaques": [{"numero": "1", "texto": "um"}]}
        achados, rascunho = pj.destaques_de(pronta, "qualquer 50% coisa", [50])
        self.assertFalse(rascunho)
        self.assertEqual(achados, [{"numero": "1", "texto": "um"}])


class Pagina(unittest.TestCase):
    def projeto(self, **extra):
        p = {"slug": "x", "titulo": "T", "frase": "F", "categoria": "Decisão para empresa",
             "github": "https://github.com/CarvalhoO3/x", "tecnologias": ["SQL", "Python"],
             "destaques": [{"numero": "10%", "texto": "de algo"}, {"numero": "R$ 5", "texto": "por item"}]}
        p.update(extra)
        return p

    def test_virgula_dentro_de_parenteses_nao_separa(self):
        self.assertEqual(pj.tecnologias_de("Tecnologias: Firebase (Auth, Firestore, Hosting), SQL."),
                         ["Firebase", "SQL"])

    def test_vitrine_aparece_no_topo_e_uma_vez_no_indice(self):
        v = {"ordem": 1, "destaque": 1, "nome_curto": "X", "rotulo": "por item",
             "pergunta": "Quanto custa?", "decisao": "Comprar."}
        dados = {"projetos": [self.projeto(vitrine=v), self.projeto(slug="y")]}
        self.assertIn("R$ 5", pj.achados_html(dados))
        self.assertIn('id="vitrine-x"', pj.vitrines_html(dados))
        indice = pj.bloco_html(dados)
        self.assertEqual(indice.count('class="item"'), 2)
        self.assertIn('href="#vitrine-x"', indice)

    def test_vitrine_recusa_numero_sem_fonte(self):
        v = {"ordem": 1, "destaque": 0, "nome_curto": "X", "rotulo": "de algo, contra 99%",
             "pergunta": "?", "decisao": "."}
        with self.assertRaises(SystemExit):
            pj.achados_html({"projetos": [self.projeto(vitrine=v)]})

    def test_stack_conta_os_projetos(self):
        dados = {"projetos": [self.projeto(), self.projeto(slug="y", tecnologias=["Firebase"])]}
        self.assertEqual(pj.stack_frase(dados), "SQL e Python em 1 dos 2 projetos.")


if __name__ == "__main__":
    unittest.main()
