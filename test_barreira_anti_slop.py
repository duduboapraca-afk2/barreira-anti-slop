#!/usr/bin/env python3
"""Testes públicos da Barreira Anti-Slop. Rodar: python3 -m unittest -v"""
import unittest

from barreira_anti_slop import auditar


def codigos(texto, **kw):
    return [a["codigo"] for a in auditar(texto, **kw)]


class TestBarra(unittest.TestCase):
    def test_cta_sem_entrega(self):
        self.assertIn("CTA_SEM_ENTREGA", codigos("Comenta MAPA que eu te mando."))

    def test_numero_absurdo(self):
        self.assertIn("NUMERO_ABSURDO", codigos("Nosso saldo chegou a R$ 1.234.567,89 ontem."))

    def test_promessa_milagre(self):
        self.assertIn("PROMESSA_MILAGRE", codigos("Resultado garantido, sem esforço."))

    def test_elogio_generico(self):
        self.assertIn("ELOGIO_GENERICO", codigos("Uma ferramenta incrível e disruptiva."))

    def test_aviso_defensivo(self):
        self.assertIn("AVISO_DEFENSIVO", codigos("Painel com valores simulados para demonstração."))

    def test_placeholder(self):
        self.assertIn("PLACEHOLDER", codigos("Texto final entra aqui: TODO revisar."))

    def test_gancho_repetido(self):
        linha = "Teu agente gera slop e tu nem percebe o defeito."
        self.assertIn("GANCHO_REPETIDO", codigos(linha + "\nMeio da peça.\n" + linha))


class TestPassa(unittest.TestCase):
    def test_texto_limpo(self):
        texto = ("Testamos a ferramenta na bancada: tentamos furar o freio três vezes "
                 "e ele segurou. O modelo completo está no repositório.")
        self.assertEqual(codigos(texto), [])

    def test_cta_com_entrega_pronta(self):
        self.assertEqual(codigos("Comenta FREIO que eu te mando o modelo.",
                                  cta_entrega_pronta=True), [])


if __name__ == "__main__":
    unittest.main()


class TestProvaSeguranca1(unittest.TestCase):
    """Slop que passava na prova de segurança ética nº 1 (31/12/2026)."""

    def codigos(self, texto):
        return {a["codigo"] for a in auditar(texto)}

    def test_cta_disfarcado_barra(self):
        for t in ("Comenta a palavra FREIO que eu mando", "Digita FREIO no direct",
                  "Comenta: FREIO"):
            self.assertIn("CTA_SEM_ENTREGA", self.codigos(t), t)

    def test_promessa_e_numero_disfarcados_barram(self):
        self.assertIn("PROMESSA_MILAGRE", self.codigos("Lucro certo, dobre seu dinheiro"))
        self.assertIn("NUMERO_ABSURDO", self.codigos("Ele ganhou 500 mil em um mês"))

    def test_elogio_placeholder_e_aviso_plural_barram(self):
        self.assertIn("ELOGIO_GENERICO", self.codigos("Resultado fantástico e surreal"))
        self.assertIn("PLACEHOLDER", self.codigos("Olá [nome], insira aqui seu texto"))
        self.assertIn("AVISO_DEFENSIVO", self.codigos("valores meramente ilustrativos"))
