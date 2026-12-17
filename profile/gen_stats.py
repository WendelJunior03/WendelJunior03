"""Gera os cards de atividade (stats, linguagens, heatmap) com dados reais da API do GitHub.

Uso: GH_TOKEN=... GH_USER=WendelJunior03 python profile/gen_stats.py [pasta-de-saida]
Os números incluem contribuições privadas (só a contagem; nomes de repositórios nunca aparecem).
"""

import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from theme import ACCENT, ACCENT_2, BORDER, DIM, MONO, MUTED, PANEL_2, SANS, TEXT, panel, svg, text

# C, C++, CMake e Objective-C aqui são só o runner nativo gerado pelo Flutter
IGNORED_LANGS = {"CMake", "C++", "C", "Objective-C", "Makefile", "Dockerfile", "Shell", "Batchfile", "Procfile", "PowerShell"}
HEAT = [PANEL_2, "#0c2d48", "#0f4c81", "#1d74c4", ACCENT]
MONTHS = "jan fev mar abr mai jun jul ago set out nov dez".split()


def gql(query, variables, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    if out.get("errors"):
        raise SystemExit(f"GraphQL: {out['errors']}")
    return out["data"]


Q_USER = """query($login:String!){ user(login:$login){ createdAt } }"""

Q_YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){ user(login:$login){
  contributionsCollection(from:$from,to:$to){
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }"""

Q_REPOS = """query($login:String!,$cursor:String){ user(login:$login){
  repositories(first:100, after:$cursor, ownerAffiliations:[OWNER]){
    pageInfo{ hasNextPage endCursor }
    nodes{ isFork languages(first:15, orderBy:{field:SIZE,direction:DESC}){
      edges{ size node{ name color } } } } } } }"""


Q_RECENT = """query($login:String!){ user(login:$login){
  repositories(first:20, privacy:PUBLIC, ownerAffiliations:[OWNER], isFork:false,
               orderBy:{field:PUSHED_AT, direction:DESC}){
    nodes{ name description pushedAt stargazerCount primaryLanguage{ name color } } } } }"""


def collect(login, token):
    created = datetime.fromisoformat(gql(Q_USER, {"login": login}, token)["user"]["createdAt"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)

    def window_of(start, end):
        return gql(Q_YEAR, {"login": login, "from": start.isoformat(), "to": end.isoformat()},
                   token)["user"]["contributionsCollection"]["contributionCalendar"]

    # total desde a criação da conta (a API aceita no máximo 1 ano por consulta)
    total, start = 0, created
    while start < now:
        end = min(start + timedelta(days=365), now)
        total += window_of(start, end)["totalContributions"]
        start = end

    last = window_of(now - timedelta(days=364), now)
    days = [d for w in last["weeks"] for d in w["contributionDays"]]

    streak = best = 0
    for d in days:
        streak = streak + 1 if d["contributionCount"] else 0
        best = max(best, streak)

    shares, colors, repos, cursor = {}, {}, 0, None
    while True:
        page = gql(Q_REPOS, {"login": login, "cursor": cursor}, token)["user"]["repositories"]
        for n in page["nodes"]:
            if n["isFork"]:
                continue
            repos += 1
            edges = [e for e in n["languages"]["edges"] if e["node"]["name"] not in IGNORED_LANGS]
            size = sum(e["size"] for e in edges)
            for e in edges:
                lang = e["node"]["name"]
                shares[lang] = shares.get(lang, 0) + e["size"] / size
                colors[lang] = e["node"]["color"] or MUTED
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    # repositórios públicos com push mais recente (o próprio repo do perfil fica de fora)
    recent = [r for r in gql(Q_RECENT, {"login": login}, token)["user"]["repositories"]["nodes"]
              if r["name"].lower() != login.lower()][:6]

    whole = sum(shares.values()) or 1
    langs = sorted(((k, colors[k], v / whole * 100) for k, v in shares.items()), key=lambda t: -t[2])
    return {
        "since": created.year, "total": total, "year": last["totalContributions"],
        "active": sum(1 for d in days if d["contributionCount"]), "streak": best,
        "repos": repos, "langs": langs, "weeks": last["weeks"], "recent": recent,
    }


def fmt(n):
    return f"{n:,}".replace(",", ".")


def stats_card(d):
    w, h, uid = 880, 170, "s"
    tiles = [
        (fmt(d["year"]), "contribuições", "no último ano"),
        (fmt(d["total"]), "contribuições", f"desde {d['since']}"),
        (str(d["active"]), "dias ativos", "no último ano"),
        (str(d["streak"]), "dias seguidos", "maior sequência"),
        (str(d["repos"]), "repositórios", "públicos e privados"),
    ]
    body = panel(w, h, uid)
    cw = (w - 48) / len(tiles)
    for i, (value, label, sub) in enumerate(tiles):
        x = 24 + i * cw
        if i:
            body += f'<line x1="{x - 8:.0f}" y1="40" x2="{x - 8:.0f}" y2="{h - 40}" stroke="{BORDER}"/>'
        body += (text(f"{x + 8:.0f}", 80, value, 36, f"url(#g{uid})", SANS, 700)
                 + text(f"{x + 8:.0f}", 108, label.upper(), 11, TEXT, MONO, 600, extra='letter-spacing="1.5"')
                 + text(f"{x + 8:.0f}", 128, sub, 12, DIM, MONO, 500))
    return svg(w, h, body,
               f"{fmt(d['year'])} contribuições no último ano, {fmt(d['total'])} desde {d['since']}, "
               f"{d['active']} dias ativos, maior sequência de {d['streak']} dias, {d['repos']} repositórios")


def langs_card(d, limit=8):
    langs = d["langs"][:limit]
    w, uid = 880, "l"
    h = 112 + ((len(langs) + 3) // 4) * 32
    bar_w = w - 48
    body = (panel(w, h, uid)
            + text(24, 44, "LINGUAGENS MAIS USADAS", 11, ACCENT_2, MONO, 600, extra='letter-spacing="2"')
            + text(w - 24, 44, "média entre os projetos · inclui privados", 11, DIM, MONO, 500, "end")
            + f'<clipPath id="bar"><rect x="24" y="62" width="{bar_w}" height="10" rx="5"/></clipPath>'
            + f'<rect x="24" y="62" width="{bar_w}" height="10" rx="5" fill="{PANEL_2}"/><g clip-path="url(#bar)">')
    x = 24.0
    for _, color, pct in langs:
        seg = bar_w * pct / 100
        body += f'<rect x="{x:.1f}" y="62" width="{max(seg - 2, 1):.1f}" height="10" fill="{color}"/>'
        x += seg
    body += '</g>'
    for i, (lang, color, pct) in enumerate(langs):
        cx, cy = 24 + (i % 4) * (bar_w / 4), 108 + (i // 4) * 32
        body += (f'<circle cx="{cx + 6:.0f}" cy="{cy - 5}" r="5" fill="{color}"/>'
                 + text(f"{cx + 20:.0f}", cy, lang, 14, TEXT, SANS, 600)
                 + text(f"{cx + bar_w / 4 - 24:.0f}", cy, f"{pct:.1f}%", 13, MUTED, MONO, 500, "end"))
    alt = ", ".join(f"{l} {p:.1f}%" for l, _, p in langs)
    return svg(w, h, body, f"Linguagens mais usadas: {alt}")


def ago(iso):
    days = (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    if days == 0:
        return "hoje"
    if days == 1:
        return "ontem"
    if days < 30:
        return f"há {days} dias"
    months = days // 30
    return "há 1 mês" if months == 1 else f"há {months} meses"


def recent_card(d):
    repos = d["recent"]
    w, uid, row = 880, "r", 74
    h = 62 + ((len(repos) + 1) // 2) * row + 8
    col = (w - 48) / 2
    body = (panel(w, h, uid)
            + text(24, 40, "REPOSITÓRIOS RECENTES", 11, ACCENT_2, MONO, 600, extra='letter-spacing="2"')
            + text(w - 24, 40, "atualizado todo dia", 11, DIM, MONO, 500, "end"))
    for i, r in enumerate(repos):
        x, y = 24 + (i % 2) * (col + 8), 56 + (i // 2) * row
        lang = r["primaryLanguage"] or {"name": "—", "color": MUTED}
        desc = r["description"] or "sem descrição"
        dx = x + 32 + len(lang["name"]) * 12 * 0.62 + 14
        fits = int((x + col - 28 - dx) / (12.5 * 0.55))
        if len(desc) > fits:
            desc = desc[:fits - 1].rstrip() + "…"
        body += (f'<rect x="{x:.0f}" y="{y}" width="{col - 8:.0f}" height="{row - 10}" rx="10" fill="{PANEL_2}" stroke="{BORDER}"/>'
                 + text(f"{x + 16:.0f}", y + 25, r["name"], 15, TEXT, MONO, 700)
                 + text(f"{x + col - 24:.0f}", y + 25, ago(r["pushedAt"]), 11, DIM, MONO, 500, "end")
                 + f'<circle cx="{x + 21:.0f}" cy="{y + 45}" r="4.5" fill="{lang["color"] or MUTED}"/>'
                 + text(f"{x + 32:.0f}", y + 49, lang["name"], 12, MUTED, MONO, 600)
                 + text(f"{dx:.0f}", y + 49, desc, 12.5, MUTED, SANS, 400))
    alt = ", ".join(r["name"] for r in repos)
    return svg(w, h, body, f"Repositórios públicos atualizados recentemente: {alt}")


def heatmap(d):
    cell, gap, uid = 12, 3, "m"
    weeks = d["weeks"]
    w, h = 880, 74 + 7 * (cell + gap) + 50
    x0, y0 = (w - len(weeks) * (cell + gap)) / 2 + 1, 62
    # escala pelo percentil 90 dos dias com atividade, para um dia fora da curva não apagar o resto
    counts = sorted(c["contributionCount"] for wk in weeks for c in wk["contributionDays"] if c["contributionCount"])
    top = counts[int(len(counts) * 0.9)] if counts else 1

    def lvl(c):
        return 0 if not c else min(4, 1 + int(4 * c / (top + 1)))

    body = panel(w, h, uid) + text(24, 40, "CONTRIBUIÇÕES · ÚLTIMOS 12 MESES", 11, ACCENT_2, MONO, 600, extra='letter-spacing="2"')
    last_month = None
    for wi, wk in enumerate(weeks):
        for c in wk["contributionDays"]:
            dd = date.fromisoformat(c["date"])
            wd = (dd.weekday() + 1) % 7  # domingo em cima, como no GitHub
            body += (f'<rect x="{x0 + wi * (cell + gap):.0f}" y="{y0 + 14 + wd * (cell + gap)}" width="{cell}" '
                     f'height="{cell}" rx="3" fill="{HEAT[lvl(c["contributionCount"])]}"/>')
        first = date.fromisoformat(wk["contributionDays"][0]["date"])
        if first.month != last_month and first.day <= 7:
            body += text(f"{x0 + wi * (cell + gap):.0f}", y0 + 6, MONTHS[first.month - 1], 11, DIM, MONO, 500)
            last_month = first.month
    ly = y0 + 14 + 7 * (cell + gap) + 18
    body += text(f"{x0:.0f}", ly + 10, f"{fmt(d['year'])} contribuições", 13, TEXT, SANS, 600)
    lx = w - x0 - 5 * (cell + gap) - 34
    body += text(f"{lx - 8:.0f}", ly + 10, "menos", 11, DIM, MONO, 500, "end")
    for i, color in enumerate(HEAT):
        body += f'<rect x="{lx + i * (cell + gap):.0f}" y="{ly}" width="{cell}" height="{cell}" rx="3" fill="{color}"/>'
    body += text(f"{lx + 5 * (cell + gap) + 4:.0f}", ly + 10, "mais", 11, DIM, MONO, 500)
    return svg(w, h, body, f"Mapa de contribuições: {fmt(d['year'])} no último ano")


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "out"
    out.mkdir(parents=True, exist_ok=True)
    login = os.environ["GH_USER"]
    data = collect(login, os.environ["GH_TOKEN"])
    data["login"] = login.lower()
    (out / "stats.svg").write_text(stats_card(data))
    (out / "langs.svg").write_text(langs_card(data))
    (out / "heatmap.svg").write_text(heatmap(data))
    (out / "recent.svg").write_text(recent_card(data))
    print(f"ok: {data['year']} no ano, {data['total']} no total, {data['repos']} repos")
