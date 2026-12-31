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

REGRAS = [
    ("CTA_SEM_ENTREGA",
     r"\b(comenta|digita|manda|escreve|responde)(?:\s+|\s*[:\-]\s*)(a palavra\s+|aqui\s+)?[A-Z]{3,}\b",
     "CTA palavra-chave exige entrega pronta registrada (--cta-entrega-pronta)"),
    ("NUMERO_ABSURDO",
     r"saldo.{0,20}R\$\s?[\d.]{4,}|R\$\s?\d{1,3}(\.\d{3}){2,}|"
     r"\b(ganhou|faturou|lucrou|fez)\s+(R\$\s?)?\d+\s*(mil|milh[õo]es|bi)\b|"
     r"R\$\s?\d+\s*(milh[ãa]o|milh[õo]es|bilh[ãa]o|bilh[õo]es)\b",
     "Número que quem é do meio não crê"),
    ("PROMESSA_MILAGRE",
     r"\b(milagre|garantido|100%|sem esfor[çc]o|fique rico|lucro certo|"
     r"dobre (seu|o) dinheiro|renda garantida|resultado garantido|"
     r"sem risco|dinheiro f[áa]cil)\b",
     "Promessa sem prova"),
    ("ELOGIO_GENERICO",
     r"\b(incr[íi]vel|revolucion[áa]rio|game.?changer|disruptivo|"
     r"fant[áa]stico|surreal|extraordin[áa]rio|fenomenal|espetacular)\b",
     "Elogio genérico = slop de texto"),
    ("AVISO_DEFENSIVO",
     r"\b(valores simulados|apenas ilustrativos?|meramente ilustrativos?|"
     r"imagens ilustrativas|fins ilustrativos)\b",
     "Aviso defensivo quebra credibilidade; rótulo só quando a verdade ou a plataforma exige"),
    ("PLACEHOLDER",
     r"\b(lorem|TODO|XXX|placeholder|insira aqui|seu texto aqui)\b|"
     r"\[[a-zà-ÿ ]{2,30}\]|\{\{[^}]+\}\}",
     "Placeholder vazando pra peça"),
]


def auditar(texto: str, cta_entrega_pronta: bool = False) -> list[dict]:
    """Retorna a lista de defeitos encontrados (vazia = passou)."""
    achados = []
    for codigo, padrao, motivo in REGRAS:
        for m in re.finditer(padrao, texto, re.I):
            if codigo == "CTA_SEM_ENTREGA" and cta_entrega_pronta:
                continue
            achados.append({"codigo": codigo, "trecho": m.group(0)[:60], "motivo": motivo})
    # Mesmice estrutural: mesma linha longa repetida.
    linhas = [re.sub(r"[^a-zà-ÿ0-9 ]", "", l.strip().lower())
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
