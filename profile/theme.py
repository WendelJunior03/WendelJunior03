"""Paleta e helpers de SVG compartilhados pelos geradores do perfil."""

from html import escape

BG = "#07090d"
PANEL = "#0d1117"
PANEL_2 = "#111824"
BORDER = "#1f2a37"
TEXT = "#e6edf3"
MUTED = "#7d8a9c"
DIM = "#4b5768"
# paleta "azul elétrico"
ACCENT = "#38bdf8"      # destaque principal: cursores, pontos, números
ACCENT_2 = "#7dd3fc"    # textos de destaque: cargo, selos, prompts
INDIGO = "#818cf8"      # etiquetas de tecnologia
GRAD = ("#38bdf8", "#6366f1", "#818cf8")
# sintaxe do editor do cabeçalho
KEYWORD = "#c4b5fd"
IDENT = "#7dd3fc"
STRING = "#a5d6ff"
AMBER = "#fbbf24"

# SVG dentro de <img> não carrega fontes externas: pilhas de fontes do sistema.
SANS = "'Segoe UI', Inter, -apple-system, Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'SF Mono', 'Cascadia Code', Menlo, Consolas, monospace"


def esc(s):
    return escape(str(s), quote=True)


def text(x, y, s, size, fill, family=SANS, weight=400, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
            f'<title>{esc(title)}</title>{body}</svg>\n')


def wrap(s, size, max_w, factor=0.53):
    """Quebra o texto em linhas pela largura média estimada dos caracteres."""
    per_line = max(1, int(max_w / (size * factor)))
    lines, cur = [], ""
    for word in s.split():
        nxt = f"{cur} {word}".strip()
        if len(nxt) > per_line and cur:
            lines.append(cur)
            cur = word
        else:
            cur = nxt
    if cur:
        lines.append(cur)
    return lines


def defs(uid):
    """Gradientes e grade de fundo; `uid` evita colisão de ids entre SVGs."""
    return (f'<defs>'
            f'<linearGradient id="g{uid}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{GRAD[0]}"/><stop offset=".55" stop-color="{GRAD[1]}"/>'
            f'<stop offset="1" stop-color="{GRAD[2]}"/></linearGradient>'
            f'<linearGradient id="p{uid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{PANEL_2}"/><stop offset="1" stop-color="{PANEL}"/></linearGradient>'
            f'<radialGradient id="glow{uid}" cx="0" cy="0" r="1">'
            f'<stop offset="0" stop-color="{ACCENT}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>'
            f'<pattern id="grid{uid}" width="24" height="24" patternUnits="userSpaceOnUse">'
            f'<path d="M24 0H0V24" fill="none" stroke="{BORDER}" stroke-opacity=".45"/></pattern>'
            f'</defs>')


def panel(w, h, uid, glow=True, grid=False):
    """Fundo de card: gradiente escuro, borda fina, brilho no canto e grade opcional."""
    out = defs(uid) + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="url(#p{uid})" stroke="{BORDER}"/>'
    if grid:
        out += f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="url(#grid{uid})"/>'
    if glow:
        out += (f'<ellipse cx="0" cy="0" rx="{w * .55}" ry="{h * .9}" fill="url(#glow{uid})" '
                f'transform="translate(0 0)"/>')
    # filete de destaque no topo
    out += f'<rect x="28" y="0" width="{min(160, w / 3)}" height="2" rx="1" fill="url(#g{uid})"/>'
    return out


def traffic(x, y):
    return "".join(f'<circle cx="{x + i * 18}" cy="{y}" r="5.5" fill="{c}"/>'
                   for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))


def chip(x, y, label, color=ACCENT_2, size=12):
    w = len(label) * size * 0.62 + 20
    return (f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="{color}" fill-opacity=".1" '
            f'stroke="{color}" stroke-opacity=".4"/>'
            + text(f"{x + w / 2:.0f}", y + 16.5, label, size, color, MONO, 600, "middle")), w


def fade_in(begin, dur=0.4):
    """Aparece depois de `begin` segundos; renderizadores sem animação mostram tudo visível."""
    total = begin + dur
    return (f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{begin / total:.3f};1" '
            f'dur="{total:.2f}s" fill="freeze"/>')
