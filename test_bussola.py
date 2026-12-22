"""Testes do Factory Method, do Composite e dos serviços. Correr com: python -m unittest -v"""
import unittest
from datetime import date

import dominio
from app import app
from atividades import (Atividade, CriadorAtividade, Entrega, Leitura, ParticipacaoForum,
                        TesteFormativo, criador_para)
from roteiro import ElementoRoteiro, GrupoRoteiro, RoteiroUC, Topico

HOJE = date(2026, 12, 6)


class FactoryMethodTest(unittest.TestCase):
    def test_cada_tipo_cria_a_classe_certa(self):
        base = {"id": "x", "titulo": "t", "topico": 1, "prazo": "2026-12-01"}
        esperado = {"leitura": Leitura, "teste": TesteFormativo, "forum": ParticipacaoForum, "entrega": Entrega}
        for tipo, classe in esperado.items():
            a = criador_para(tipo).construir({**base, "tipo": tipo})
            self.assertIsInstance(a, classe)
            self.assertIsInstance(a, Atividade)

    def test_regras_de_conclusao_diferentes(self):
        base = {"id": "x", "titulo": "t", "topico": 1, "prazo": "2026-12-01"}
        teste = criador_para("teste").construir({**base, "nota_minima": 60})
        self.assertTrue(teste.concluida({"nota": 60}))
        self.assertFalse(teste.concluida({"nota": 59}))
        forum = criador_para("forum").construir({**base, "mensagens_minimas": 2})
        self.assertFalse(forum.concluida({"mensagens": 1}))
        self.assertTrue(forum.em_atraso({}, HOJE))

    def test_campo_em_falta_e_tipo_desconhecido(self):
        with self.assertRaises(ValueError):
            criador_para("leitura").construir({"id": "x", "titulo": "t", "topico": 1})
        with self.assertRaises(ValueError):
            criador_para("podcast")

    def test_tipo_novo_sem_mexer_no_motor(self):
        class Podcast(Atividade):
            tipo = "podcast"
            def concluida(self, registo):
                return registo.get("minutos", 0) >= 20

        class CriadorPodcast(CriadorAtividade):
            def criar_atividade(self, comuns, dados):
                return Podcast(**comuns)

        a = CriadorPodcast().construir({"id": "p", "titulo": "t", "topico": 1, "prazo": "2026-12-01"})
        uc = RoteiroUC("X", "UC de teste").adicionar(Topico(1).adicionar(a))
        r = dominio.calcular_progresso(uc, {"p": {"minutos": 25}}, HOJE)
        self.assertEqual(r["atividades_concluidas"], 1)


class ProgressoTest(unittest.TestCase):
    def test_valores_dos_estudantes_de_exemplo(self):
        roteiro = dominio.montar_roteiro("22304")
        self.assertEqual(roteiro.contar_atividades(), 12)
        r1 = dominio.calcular_progresso(roteiro, dominio.REGISTOS_EXEMPLO["1001"], HOJE)
        r2 = dominio.calcular_progresso(roteiro, dominio.REGISTOS_EXEMPLO["1002"], HOJE)
        self.assertEqual(r1["atividades_concluidas"], 10)
        self.assertEqual(r1["atividades_em_atraso"], 0)
        self.assertTrue(r1["em_dia_topico_atual"])
        self.assertEqual(r2["atividades_em_atraso"], 4)
        self.assertFalse(r2["em_dia_topico_atual"])


class CompositeTest(unittest.TestCase):
    def setUp(self):
        self.roteiro = dominio.montar_roteiro("22304")
        self.reg = dominio.REGISTOS_EXEMPLO["1002"]

    def test_arvore_uc_topicos_atividades(self):
        self.assertIsInstance(self.roteiro, RoteiroUC)
        topicos = self.roteiro.topicos()
        self.assertEqual([t.numero for t in topicos], [1, 2, 3, 4, 5])
        for t in topicos:
            self.assertTrue(all(isinstance(f, Atividade) for f in t.filhos))

    def test_folha_e_grupo_tem_a_mesma_interface(self):
        topico1 = self.roteiro.topicos()[0]
        folha = topico1.filhos[0]
        for no in (self.roteiro, topico1, folha):
            self.assertIsInstance(no, ElementoRoteiro)
            self.assertIn(no.percentagem(self.reg), range(0, 101))
        self.assertEqual(folha.contar_atividades(), 1)
        self.assertTrue(topico1.concluido(self.reg))

    def test_grupo_agrega_os_filhos(self):
        soma = sum(t.contar_concluidas(self.reg) for t in self.roteiro.topicos())
        self.assertEqual(self.roteiro.contar_concluidas(self.reg), soma)
        self.assertEqual(self.roteiro.contar_em_atraso(self.reg, HOJE), 4)

    def test_grupos_aninhados(self):
        bloco = GrupoRoteiro("Bloco A")
        bloco.adicionar(self.roteiro.topicos()[0]).adicionar(self.roteiro.topicos()[1])
        self.assertEqual(bloco.contar_atividades(), 4)

    def test_folha_nao_gere_filhos(self):
        folha = self.roteiro.folhas()[0]
        self.assertFalse(hasattr(folha, "adicionar"))


class RestricoesCompositeTest(unittest.TestCase):
    """Melhorias sugeridas no fórum do Tópico 5 (regras de composição e grupo vazio)."""

    def setUp(self):
        self.folha = criador_para("leitura").construir(
            {"id": "x", "titulo": "t", "topico": 1, "prazo": "2026-12-01"})

    def test_topico_so_aceita_atividades(self):
        with self.assertRaises(TypeError):
            Topico(1).adicionar(Topico(2))

    def test_uc_so_aceita_topicos(self):
        with self.assertRaises(TypeError):
            RoteiroUC("X", "UC").adicionar(self.folha)
        RoteiroUC("X", "UC").adicionar(Topico(1).adicionar(self.folha))

    def test_topico_vazio_nao_tem_percentagem_nem_esta_concluido(self):
        vazio = Topico(9)
        self.assertIsNone(vazio.percentagem({}))
        self.assertFalse(vazio.concluido({}))
        self.assertIsNone(vazio.descrever({})["prazo_final"])

    def test_topico_vazio_nao_conta_como_concluido_na_uc(self):
        uc = RoteiroUC("X", "UC").adicionar(Topico(1).adicionar(self.folha)).adicionar(Topico(2))
        r = dominio.calcular_progresso(uc, {"x": {"lida": True}}, HOJE)
        self.assertEqual((r["topicos_concluidos"], r["percentagem_roteiro"]), (1, 100))


class ServicosTest(unittest.TestCase):
    def setUp(self):
        self.c = app.test_client()

    def test_registo_e_contrato_inalterados(self):
        self.assertEqual(len(self.c.get("/json-params").get_json()), 7)
        lista = self.c.get("/analytics-list").get_json()
        self.assertEqual((len(lista["quantAnalytics"]), len(lista["qualAnalytics"])), (9, 3))
        self.assertEqual(set(self.c.get("/").get_json()),
                         {"name", "config_url", "json_params_url", "user_url", "analytics_url", "analytics_list_url"})

    def test_deploy_e_analytics(self):
        url = self.c.get("/deploy?activityID=fm1").get_data(as_text=True)
        self.assertTrue(url.endswith("/atividade?activityID=fm1"))
        dados = self.c.post("/analytics", json={"activityID": "fm1"}).get_json()
        self.assertEqual(len(dados), 2)
        for chave in ("quantAnalytics", "qualAnalytics"):
            itens = dados[0][chave]
            contrato = dominio.CONTRATO_ANALYTICS[chave]
            self.assertEqual([(i["name"], i["type"]) for i in itens],
                             [(a["name"], a["type"]) for a in contrato])
            self.assertTrue(all(set(i) == {"name", "type", "value"} for i in itens))
        url = dados[0]["qualAnalytics"][0]["value"]
        self.assertEqual(self.c.get(url.replace("http://localhost", "")).status_code, 200)

    def test_roteiro_mostra_classes_criadas(self):
        r = self.c.get("/roteiro?activityID=fm1").get_json()
        self.assertEqual(r["tipo"], "uc")
        classes = {a["classe"] for t in r["filhos"] for a in t["filhos"]}
        self.assertEqual(classes, {"Leitura", "TesteFormativo", "ParticipacaoForum", "Entrega"})


    def test_roteiro_com_progresso_do_estudante(self):
        r = self.c.get("/roteiro?activityID=fm1&stdID=1001").get_json()
        self.assertIn("percentagem", r)
        self.assertTrue(all("percentagem" in t for t in r["filhos"]))


if __name__ == "__main__":
    unittest.main()
