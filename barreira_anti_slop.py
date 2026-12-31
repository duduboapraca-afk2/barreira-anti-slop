#!/usr/bin/env python3
"""Barreira Anti-Slop — anti-slop linter for AI-generated content.

Nomeia defeito de mesmice/credibilidade ANTES da peça sair.
Uso: python3 barreira_anti_slop.py <arquivo.txt|md> [--cta-entrega-pronta]
Sai com código 1 se barrar. Não certifica qualidade visual nem verdade
do conteúdo: conferência humana continua sendo o gate final.
"""
import pathlib
import re
import sys
import unicodedata

# CTA: verbo em qualquer caixa, palavra-chave em CAIXA ALTA (convenção
# do formato) — assim "manda mensagem" e "comenta aqui embaixo" não
# viram falso positivo. Palavra minúscula só conta com contexto de
# entrega ("comenta freio que eu mando"). Separador pode ser emoji,
# markdown ou pontuação; palavra espaçada (F R E I O) também conta.
_CTA_VERBO = r"(?i:comenta|digita|manda|escreve|responde|comment|type|send)"
_CTA_SEP = r"(?:[\s:\-—*`\"'“”()\[\]]|[^\w\s]){1,6}"
_CTA_PREENCHE = r"(?i:(?:a palavra|la palabra|aqui|here)\s+)?"
_CTA_CHAVE = r"(?:[A-ZÀ-Þ]{3,}|(?:[A-ZÀ-Þ]\s+){2,}[A-ZÀ-Þ])\b"

REGRAS = [
    ("CTA_SEM_ENTREGA",
     rf"\b{_CTA_VERBO}{_CTA_SEP}{_CTA_PREENCHE}{_CTA_CHAVE}|"
     rf"\b{_CTA_VERBO}{_CTA_SEP}{_CTA_PREENCHE}[a-zà-ÿ]{{3,}}\s+"
     r"(?i:que eu (?:te )?mando|no direct|pra receber|para receber)\b|"
     rf"(?i:\bme chama no direct com (?:a palavra )?){_CTA_CHAVE}",
     "CTA palavra-chave exige entrega pronta registrada (--cta-entrega-pronta)"),
    ("NUMERO_ABSURDO",
     r"saldo.{0,20}(?:R\$\s?[\d.]{4,}|\d+\s*mil\b)|R\$\s?\d{1,3}(\.\d{3}){2,}|"
     r"\b(ganhou|faturou|lucrou|fez)\s+(R\$\s?)?\d+(?:[.,]\d+)?\s*(mil|milh[õo]es|bi)\b|"
     r"\b(ganhou|faturou|lucrou)\s+(cem|duzentos|trezentos|quatrocentos|quinhentos|"
     r"seiscentos|setecentos|oitocentos|novecentos)\s+mil\b|"
     r"R\$\s?\d+(?:[.,]\d+)?\s*(milh[ãa]o|milh[õo]es|bilh[ãa]o|bilh[õo]es)\b",
     "Número que quem é do meio não crê"),
    ("PROMESSA_MILAGRE",
     r"\b(milagre|garantid[oa]s?|100\s?%|sem esfor[çc]o|zero esfor[çc]o|"
     r"fique rico|lucro certo|ganho certo|dobre (seu|o) dinheiro|"
     r"sem risco|dinheiro f[áa]cil|guaranteed|risk[- ]free)\b",
     "Promessa sem prova"),
    ("ELOGIO_GENERICO",
     r"\b(incr[íi]vel|revolucion[áa]rio|game.?changer|disruptivo|"
     r"fant[áa]stico|surreal|extraordin[áa]rio|fenomenal|espetacular|"
     r"amazing|revolutionary|mind.?blowing)\b",
     "Elogio genérico = slop de texto"),
    ("AVISO_DEFENSIVO",
     r"\b(valores simulados|dados fict[íi]cios|"
     r"(?:apenas|meramente|fins)?\s*ilustrativ[oa]s?)\b",
     "Aviso defensivo quebra credibilidade; rótulo só quando a verdade ou a plataforma exige"),
    ("PLACEHOLDER",
     # TODO/XXX só em caixa alta: "todo mês" é português, não placeholder.
     r"\b(lorem|placeholder|insira aqui|seu texto aqui)\b|(?-i:\b(?:TODO|XXX)\b)|"
     r"\[[a-zà-ÿ ]{2,30}\]|\{\{[^}]+\}\}|\{[a-zà-ÿ ]{2,30}\}|"
     r"\b00/00/0000\b|exemplo\.com|_{3,}",
     "Placeholder vazando pra peça"),
]


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texto)
                   if not unicodedata.combining(c))


def auditar(texto: str, cta_entrega_pronta: bool = False) -> list[dict]:
    """Retorna a lista de defeitos encontrados (vazia = passou).

    Entrada que não é texto levanta TypeError (fail-closed: não
    audita calado). Fullwidth e zero-width são normalizados antes:
    ＦＲＥＩＯ e FR\\u200bEIO contam como FREIO."""
    if not isinstance(texto, str):
        raise TypeError("auditar espera texto (str)")
    texto = unicodedata.normalize("NFKC", texto)
    texto = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", texto)
    achados = []
    for codigo, padrao, motivo in REGRAS:
        # CTA é case-sensitive na palavra-chave (o verbo já tem (?i:)
        # no padrão); as outras regras ignoram caixa.
        flags = 0 if codigo == "CTA_SEM_ENTREGA" else re.I
        for m in re.finditer(padrao, texto, flags):
            if codigo == "CTA_SEM_ENTREGA" and cta_entrega_pronta:
                continue
            achados.append({"codigo": codigo, "trecho": m.group(0)[:60], "motivo": motivo})
    # Mesmice estrutural: mesma linha longa repetida.
    linhas = [re.sub(r"[^a-z0-9 ]", "", _sem_acento(l.strip().lower()))
              for l in texto.splitlines() if len(l.strip()) > 25]
    linhas = [re.sub(r"\s+", " ", l).strip() for l in linhas]
    vistos: dict[str, int] = {}
    for l in linhas:
        vistos[l] = vistos.get(l, 0) + 1
    for l, n in vistos.items():
        if n > 1:
            achados.append({
                "codigo": "GANCHO_REPETIDO",
                "trecho": l[:60],
                "motivo": f"Mesma linha {n}x = mesmice estrutural",
            })
    return achados


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("uso: barreira_anti_slop.py <arquivo> [--cta-entrega-pronta]")
        sys.exit(2)
    texto = pathlib.Path(args[0]).read_text(encoding="utf-8", errors="ignore")
    achados = auditar(texto, "--cta-entrega-pronta" in sys.argv)
    if achados:
        print(f"BARRADO ({len(achados)} defeito(s)):")
        for a in achados:
            print(f"- {a['codigo']}: '{a['trecho']}' — {a['motivo']}")
        sys.exit(1)
    print("PASSOU na Barreira Anti-Slop (texto). Visual e verdade: conferência humana separada.")
