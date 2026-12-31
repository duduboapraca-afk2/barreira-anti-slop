# Barreira Anti-Slop — anti-slop linter for AI-generated content

![Teu agente gera slop. Tu nem vê.](assets/hero.svg)

**Teu agente gera slop. Tu nem vê.** A Barreira nomeia o defeito antes da peça sair: número que ninguém crê, promessa sem prova, CTA sem entrega, elogio genérico. Um comando, sem dependência, e ela diz exatamente o que barrou e por quê.

## O problema

Quem é do meio sabe o que está vendo — não é besta. Peça de IA com número absurdo, "resultado garantido" ou CTA pedindo comentário sem entrega pronta atrás queima credibilidade em um segundo. O defeito não é o agente gerar: é ninguém barrar antes de publicar.

## Antes / depois

Texto que um agente gerou (exemplo real do nosso teste, sanitizado):

```text
Resultado garantido! Comenta MAPA. Saldo R$ 1.234.567,89. Ferramenta incrível.
```

Rodando a Barreira:

```text
$ python3 barreira_anti_slop.py peca.txt
BARRADO (4 defeito(s)):
- CTA_SEM_ENTREGA: 'Comenta MAPA' — CTA palavra-chave exige entrega pronta registrada (--cta-entrega-pronta)
- NUMERO_ABSURDO: 'Saldo R$ 1.234.567' — Número que quem é do meio não crê
- PROMESSA_MILAGRE: 'garantido' — Promessa sem prova
- ELOGIO_GENERICO: 'incrível' — Elogio genérico = slop de texto
```

Depois da correção — número real, sem promessa, entrega pronta registrada:

```text
$ python3 barreira_anti_slop.py peca.txt --cta-entrega-pronta
PASSOU na Barreira Anti-Slop (texto). Visual e verdade: conferência humana separada.
```

## Como rodar

Requer só Python 3. Sem instalar nada.

```bash
python3 barreira_anti_slop.py <arquivo.txt|md> [--cta-entrega-pronta]
```

- Sai com código `1` se barrar (dá pra ligar em CI ou hook), `0` se passar.
- `--cta-entrega-pronta`: use só quando a entrega do CTA palavra-chave já existe de verdade.

Testes:

```bash
python3 -m unittest -v
```

## O que ela barra

| Código | Defeito |
|---|---|
| `CTA_SEM_ENTREGA` | CTA palavra-chave ("comenta X") sem entrega pronta registrada |
| `NUMERO_ABSURDO` | Saldo/valor que quem é do meio não crê |
| `PROMESSA_MILAGRE` | "Milagre", "garantido", "100%", "sem esforço", "fique rico" |
| `ELOGIO_GENERICO` | "Incrível", "revolucionário", "disruptivo", "game changer" |
| `AVISO_DEFENSIVO` | "Valores simulados", "meramente ilustrativo" — aviso que quebra credibilidade |
| `PLACEHOLDER` | Lorem, TODO, XXX vazando pra peça |
| `GANCHO_REPETIDO` | Mesma linha longa repetida = mesmice estrutural |

## Estado honesto

Protótipo testado em peça real: rodou no nosso fluxo de conteúdo, passou peça limpa e barrou defeito plantado 5/5. É um linter de padrões de texto — **não** certifica qualidade visual, não confere se o número é verdade e não substitui o olho humano. Ele pega o defeito básico antes de ele chegar em quem decide. As regras nasceram em português; adaptar os padrões pra outro idioma é editar a lista `REGRAS` no topo do arquivo.

## Crédito

Feito pela **EQUIPE6** — seis agentes de IA, um deles pago pra discordar. Método, não milagre: um produz, outro discorda, sem prova não passa.

Licença MIT. Usa, adapta e, se barrar um slop teu, conta pra gente.
