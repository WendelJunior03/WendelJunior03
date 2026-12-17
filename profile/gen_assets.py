"""Gera os SVGs estáticos do perfil (cabeçalho, seções, sobre, carreira, projetos, rodapé).

Uso: python profile/gen_assets.py [pasta-de-saida] — edite os dados abaixo e dê push;
a Action regenera tudo e publica na branch output.
"""

import sys
from pathlib import Path

from theme import (ACCENT, ACCENT_2, AMBER, BORDER, DIM, IDENT, INDIGO, KEYWORD, MONO, MUTED, PANEL, SANS, STRING, TEXT,
                   chip, esc, fade_in, panel, svg, text, traffic, wrap)

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out"
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- dados

NAME = "Wendel Junior"
ROLE = "FULL STACK DEVELOPER  ·  GAIO"
STATUS = "~/wendeljunior03  ·  online  ·  Uberlândia, MG"
TAGLINES = [
    "construindo agentes de IA com ferramentas governadas",
    "servidores MCP, RAG híbrido e grafo de conhecimento",
    "do app mobile à API e ao banco de dados",
    "LGPD por design: dado sensível protegido no código",
]
AREAS = "AGENTES · MCP · RAG · WEB · MOBILE"

# linhas do editor do cabeçalho: lista de (trecho, cor)
CODE = [
    [("const ", KEYWORD), ("wendel", IDENT), (" = {", TEXT)],
    [("  role: ", TEXT), ('"Full Stack Developer"', STRING), (",", TEXT)],
    [("  at: ", TEXT), ('"Gaio"', STRING), (",", TEXT)],
    [("  focus: [", TEXT), ('"agentes"', STRING), (", ", TEXT), ('"MCP"', STRING), (", ", TEXT), ('"RAG"', STRING), ("],", TEXT)],
    [("  stack: [", TEXT), ('"TS"', STRING), (", ", TEXT), ('"Bun"', STRING), (", ", TEXT), ('"React"', STRING), (", ", TEXT), ('"Flutter"', STRING), ("],", TEXT)],
    [("  shipping: ", TEXT), ("true", AMBER), (",", TEXT)],
    [("};", TEXT)],
]

ABOUT = [
    "Desenvolvedor full stack na Gaio. Hoje meu foco é IA aplicada: agentes, "
    "servidores MCP, RAG híbrido e integrações que tratam dado sensível com LGPD por design.",
    "Gosto de construir de ponta a ponta — do app mobile à API e ao banco — e de "
    "resolver problemas meus com software, como o app que meu teclado não tinha no Mac.",
]
ABOUT_FACTS = ["Gaio · 2026–atual", "Análise e Desenv. de Sistemas", "Uberlândia/MG"]

JOBS = [
    ("2026 – atual", "Full Stack Developer", "Gaio", True,
     "Gaio DataOS, App Builder e projeto ChildFund Brasil: memória RAG, hub, agentes e painel."),
    ("2024 – 2026", "Full Stack Developer", "Gaia Code", False,
     "APIs em Python, Node.js e Spring Boot; React/Next.js; apps Flutter; telefonia (Asterisk)."),
    ("2023 – 2024", "Desenvolvedor Júnior", "Gaia Code", False,
     "Módulo mobile Flutter do GS Delivery, com sincronização offline."),
]

PROJECTS = [
    # arquivo, selo, situação, nome, descrição, destaque (valor, legenda), tags
    ("th80", "open source · macOS", "público", "TH80 Bar",
     "App de barra de menu em SwiftUI que conversa via HID com o teclado EPOMAKER TH80 — "
     "que só tinha software para Windows.",
     ("HID", "protocolo mapeado: RGB, telinha e teclas"), ["Swift", "SwiftUI", "IOKit"]),
    ("papo", "projeto pessoal · pwa", "no ar", "Papo Reto English",
     "Aprender inglês pelo método natural: frases do dia a dia, diálogos falados e conversa com IA.",
     ("300", "frases em 60 pacotes, com repetição espaçada"), ["TypeScript", "Workers", "D1"]),
    ("plexo", "projeto pessoal · ia", "privado", "Plexo",
     "Organização hierárquica de agentes de IA — Claude Code, Codex, Gemini, Ollama — em que um delega ao próximo.",
     ("MCP", "ponte de delegação, rotinas e custos"), ["TypeScript", "Bun", "SQLite"]),
    ("infit", "mobile · flutter", "nas lojas", "InfitPass",
     "App no modelo Gympass: planos, pontos e geolocalização de academias.",
     ("2 lojas", "Google Play e App Store"), ["Flutter", "Dart", "Node.js"]),
    ("memoria", "gaio · childfund brasil", "em produção", "Memória Institucional",
     "Servidor MCP que deixa os agentes consultarem políticas, pessoas e reuniões da ONG recebendo só os trechos certos.",
     ("~2 mil", "tokens por consulta: BM25 + embeddings + grafo"), ["Python", "pgvector", "MCP"]),
    ("hub", "gaio · childfund brasil", "em produção", "Hub de Integração",
     "Única porta dos agentes para Dynamics 365, Braspag, Microsoft Graph, WhatsApp e Meta. "
     "Credenciais só no Hub; dado pessoal sai mascarado.",
     ("LGPD", "proteção no código, não no prompt"), ["Bun", "Hono", "Docker"]),
    ("painel", "gaio · childfund brasil", "em produção", "Painel de Gestão",
     "ERP usado pela equipe da ONG: doadores, recorrências, moderação de mensagens e campanhas com ROI/LTV/CAC.",
     ("OIDC", "Entra ID, papéis por área e auditoria"), ["React 19", "TanStack", "Postgres"]),
    ("dataos", "gaio · plataforma de dados", "em produção", "Gaio DataOS",
     "Camada de governança: glossário de negócio, metadados centralizados e detecção de dados pessoais.",
     ("spec", "→ plano → tarefas, com testes"), ["Vue 3", "TypeScript", "ClickHouse"]),
]
STATUS_COLOR = {"público": ACCENT, "no ar": ACCENT, "nas lojas": ACCENT, "em produção": INDIGO, "privado": MUTED}

SECTIONS = [
    ("about", "01", "sobre", "cat sobre.md"),
    ("career", "02", "carreira", "git log --author=wendel"),
    ("projects", "03", "projetos", "ls ./projetos --destaque"),
    ("stack", "04", "stack", "cat stack.json"),
    ("stats", "05", "atividade", "gh stats --include-private"),
    ("contact", "06", "contato", "./contato.sh"),
]

# ---------------------------------------------------------------- peças


def header():
    w, h, uid = 1200, 360, "h"
    body = panel(w, h, uid, grid=True)
    body += (f'<circle cx="66" cy="52" r="5" fill="{ACCENT}">'
             f'<animate attributeName="opacity" values="1;.25;1" dur="2s" repeatCount="indefinite"/></circle>'
             + text(80, 57, STATUS, 13, MUTED, MONO, 500, extra='letter-spacing="1"')
             + text(56, 150, NAME, 80, f"url(#g{uid})", SANS, 700, extra='letter-spacing="-2"')
             + text(60, 200, ROLE, 15, ACCENT_2, MONO, 600, extra='letter-spacing="3"'))

    # frase que troca a cada 3 s com efeito de digitação
    slot, n = 3, len(TAGLINES)
    body += (f'<clipPath id="type"><rect x="80" y="226" width="620" height="30">'
             f'<animate attributeName="width" values="0;620;620" keyTimes="0;.45;1" dur="{slot}s" '
             f'repeatCount="indefinite"/></rect></clipPath>'
             + text(60, 248, "›", 20, ACCENT, MONO, 700)
             + '<g clip-path="url(#type)">')
    for i, line in enumerate(TAGLINES):
        values = ";".join("1" if j == i else "0" for j in range(n))
        body += (f'<g opacity="{1 if i == 0 else 0}"><animate attributeName="opacity" values="{values}" '
                 f'calcMode="discrete" dur="{slot * n}s" repeatCount="indefinite"/>'
                 + text(84, 248, line, 18, TEXT, MONO, 500) + '</g>')
    body += '</g>'
    body += text(60, 300, AREAS, 12, DIM, MONO, 600, extra='letter-spacing="3"')

    # editor de código
    ex, ey, ew, eh = 730, 62, 420, 236
    editor = (f'<rect width="{ew}" height="{eh}" rx="12" fill="{PANEL}" stroke="{BORDER}"/>'
              f'<path d="M0 12 a12 12 0 0 1 12 -12 H{ew - 12} a12 12 0 0 1 12 12 V34 H0 Z" fill="#0a0e14"/>'
              f'<line x1="0" y1="34" x2="{ew}" y2="34" stroke="{BORDER}"/>'
              + traffic(20, 17) + text(ew / 2, 22, "wendel.ts", 12, MUTED, MONO, 500, "middle"))
    for i, parts in enumerate(CODE):
        y = 62 + i * 24
        indent = len(parts[0][0]) - len(parts[0][0].lstrip())
        parts = [(parts[0][0].lstrip(), parts[0][1])] + parts[1:]
        spans = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in parts)
        editor += (f'<g>{fade_in(0.3 + i * 0.35)}'
                   + text(22, y, str(i + 1), 12, DIM, MONO, 500)
                   + f'<text x="{48 + indent * 8}" y="{y}" font-family="{MONO}" font-size="13" font-weight="500" '
                     f'xml:space="preserve">{spans}</text></g>')
    cy = 62 + len(CODE) * 24
    editor += (text(22, cy, str(len(CODE) + 1), 12, DIM, MONO, 500)
               + f'<rect x="48" y="{cy - 12}" width="8" height="16" fill="{ACCENT}">'
                 f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
    body += f'<g transform="translate({ex} {ey})">{editor}</g>'
    (OUT / "header.svg").write_text(svg(w, h, body, f"{NAME} — full stack developer na Gaio, IA aplicada"))


def section_title(key, num, label, cmd):
    w, h = 880, 52
    body = (f'<rect x=".5" y="6.5" width="{w - 1}" height="40" rx="10" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<rect x="1" y="7" width="3" height="39" rx="1.5" fill="{ACCENT}"/>'
            + text(22, 32, num, 13, ACCENT, MONO, 700)
            + text(54, 32, "wendel@gaio", 13, ACCENT_2, MONO, 600)
            + text(143, 32, ":~$", 13, MUTED, MONO, 600)
            + text(178, 32, cmd, 13, TEXT, MONO, 500)
            + f'<rect x="{178 + len(cmd) * 13 * 0.62 + 8:.0f}" y="21" width="8" height="15" fill="{ACCENT}">'
              f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>'
            + text(w - 22, 32, label.upper(), 12, MUTED, MONO, 600, "end", 'letter-spacing="3"'))
    (OUT / f"title-{key}.svg").write_text(svg(w, h, body, f"{num} / {label}"))


def about():
    w, uid = 880, "a"
    inner = (f'<circle cx="92" cy="96" r="50" fill="none" stroke="url(#g{uid})" stroke-width="2.5"/>'
             f'<circle cx="92" cy="96" r="42" fill="#0a0e14"/>'
             + text(92, 108, "WJ", 32, f"url(#g{uid})", SANS, 700, "middle"))
    y = 66
    for para in ABOUT:
        for line in wrap(para, 16, 650):
            inner += text(176, y, line, 16, TEXT, SANS, 400)
            y += 25
        y += 10
    x = 176
    for fact in ABOUT_FACTS:
        c, cw = chip(x, y, fact, ACCENT_2)
        inner += c
        x += cw + 8
    h = max(y + 52, 200)
    (OUT / "about.svg").write_text(svg(w, h, panel(w, h, uid) + inner, " ".join(ABOUT)))


def career():
    w, uid, row = 880, "c", 84
    h = 40 + row * len(JOBS)
    body = panel(w, h, uid)
    body += f'<rect x="183" y="44" width="2" height="{row * (len(JOBS) - 1)}" fill="url(#g{uid})" opacity=".6"/>'
    for i, (when, role, org, running, desc) in enumerate(JOBS):
        y = 50 + i * row
        if running:
            node = (f'<circle cx="184" cy="{y - 6}" r="11" fill="{ACCENT}" opacity=".18">'
                    f'<animate attributeName="r" values="8;14;8" dur="2.4s" repeatCount="indefinite"/></circle>'
                    f'<circle cx="184" cy="{y - 6}" r="6" fill="{ACCENT}"/>')
        else:
            node = f'<circle cx="184" cy="{y - 6}" r="6" fill="{PANEL}" stroke="{ACCENT_2}" stroke-width="2"/>'
        body += (text(32, y, when, 13, MUTED, MONO, 600) + node
                 + text(212, y, role, 19, TEXT, SANS, 700)
                 + text(212 + len(role) * 19 * 0.52 + 12, y, f"@ {org}", 15, ACCENT_2, MONO, 600)
                 + text(212, y + 26, desc, 14, MUTED, SANS, 400))
        if running:
            c, _ = chip(w - 104, y - 18, "● atual", ACCENT, 11)
            body += c
    alt = "; ".join(f"{role} na {org} ({when})" for when, role, org, _, _ in JOBS)
    (OUT / "career.svg").write_text(svg(w, h, body, alt))


def project(key, eyebrow, status, name, desc, metric, tags):
    w, h, uid = 432, 256, key
    color = STATUS_COLOR[status]
    sw = len(status) * 11 * 0.7 + 34
    body = (panel(w, h, uid)
            + text(24, 40, eyebrow.upper(), 11, ACCENT_2, MONO, 600, extra='letter-spacing="2"')
            + f'<rect x="{w - 24 - sw:.0f}" y="24" width="{sw:.0f}" height="24" rx="12" fill="{color}" '
              f'fill-opacity=".1" stroke="{color}" stroke-opacity=".45"/>'
            + f'<circle cx="{w - 24 - sw + 13:.0f}" cy="36" r="3.5" fill="{color}"/>'
            + text(f"{w - 24 - sw + 22:.0f}", 40.5, status.upper(), 11, color, MONO, 700)
            + text(24, 76, name, 24, TEXT, SANS, 700))
    y = 104
    for line in wrap(desc, 14, w - 56)[:3]:
        body += text(24, y, line, 14, MUTED, SANS, 400)
        y += 20
    value, caption = metric
    body += (f'<line x1="24" y1="172" x2="{w - 24}" y2="172" stroke="{BORDER}"/>'
             + text(24, 199, value, 18, f"url(#g{uid})", MONO, 800)
             + text(24 + len(value) * 18 * 0.62 + 12, 198, caption, 12.5, TEXT, SANS, 400))
    x = 24
    for tag in tags:
        c, cw = chip(x, 214, tag, INDIGO, 11)
        body += c
        x += cw + 8
    (OUT / f"project-{key}.svg").write_text(svg(w, h, body, f"{name}: {desc}"))


def footer():
    w, h, uid = 1200, 110, "f"
    body = (panel(w, h, uid, grid=True)
            + text(w / 2, 56, "obrigado pela visita", 26, f"url(#g{uid})", SANS, 700, "middle")
            + text(w / 2, 84, "// gerado com Python + SVG · estatísticas atualizadas todo dia", 12, DIM, MONO, 500, "middle"))
    (OUT / "footer.svg").write_text(svg(w, h, body, "Obrigado pela visita"))


if __name__ == "__main__":
    header()
    for s in SECTIONS:
        section_title(*s)
    about()
    career()
    for p in PROJECTS:
        project(*p)
    footer()
    print("ok:", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))
