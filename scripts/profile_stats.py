import html
import json
import os
import urllib.request

USER = os.environ.get("GH_USER", "bikhizlit")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

# Colors match the shields.io badges in your README.
# Django's brand green is too dark for this background, so a lighter shade is used.
STACK = [
    ("JavaScript", "#F7DF1E"), ("TypeScript", "#3178C6"), ("Python", "#3776AB"),
    ("Node.js", "#339933"), ("Django", "#44B78B"), ("React", "#61DAFB"),
    ("PostgreSQL", "#4169E1"), ("MongoDB", "#47A248"),
]


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


user = api(f"/users/{USER}")
# Fetches up to 100 repos. Add pagination if you pass that many.
repos = api(f"/users/{USER}/repos?per_page=100&type=owner")
stars = sum(r["stargazers_count"] for r in repos)
forks = sum(r["forks_count"] for r in repos)

parts = []

cards = [
    ("Followers", user["followers"]),
    ("Public repos", user["public_repos"]),
    ("Stars earned", stars),
    ("Forks", forks),
]
for i, (label, value) in enumerate(cards):
    x = 32 + i * 206
    parts.append(
        f'<g class="fx" style="animation-delay:{0.1 * i:.1f}s">'
        f'<rect x="{x}" y="80" width="190" height="80" rx="10" fill="#161b22" stroke="#30363d"/>'
        f'<text x="{x + 20}" y="122" class="val">{value:,}</text>'
        f'<text x="{x + 20}" y="146" class="lbl">{html.escape(label)}</text>'
        f"</g>"
    )

x = 32
for i, (name, color) in enumerate(STACK):
    width = len(name) * 7 + 32
    parts.append(
        f'<g class="fx" style="animation-delay:{0.5 + 0.05 * i:.2f}s">'
        f'<rect x="{x}" y="200" width="{width}" height="28" rx="14" fill="#161b22" stroke="{color}" stroke-width="1.2"/>'
        f'<circle cx="{x + 14}" cy="214" r="5" fill="{color}"/>'
        f'<text x="{x + 26}" y="218" class="pill">{html.escape(name)}</text>'
        f"</g>"
    )
    x += width + 10

body = "".join(parts)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="250" viewBox="0 0 880 250">
  <style>
    .title {{ font: 700 24px 'Segoe UI', Ubuntu, sans-serif; fill: #00C7B7; }}
    .val {{ font: 700 28px 'Segoe UI', Ubuntu, sans-serif; fill: #c9d1d9; }}
    .lbl {{ font: 400 13px 'Segoe UI', Ubuntu, sans-serif; fill: #8b949e; }}
    .pill {{ font: 600 13px 'Segoe UI', Ubuntu, sans-serif; fill: #c9d1d9; }}
    .fx {{ animation: rise 0.6s ease-out both; }}
    .bar {{ stroke-dasharray: 300; stroke-dashoffset: 300; animation: draw 1.2s ease-out 0.2s forwards; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: none; }} }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
  </style>
  <rect width="880" height="250" rx="12" fill="#0d1117" stroke="#30363d"/>
  <text x="32" y="50" class="title">{html.escape(user.get("name") or USER)} · Backend Developer</text>
  <line class="bar" x1="32" y1="62" x2="332" y2="62" stroke="#00C7B7" stroke-width="3" stroke-linecap="round"/>
  <text x="32" y="190" class="lbl">STACK</text>
  {body}
</svg>
"""

os.makedirs("assets", exist_ok=True)
with open("assets/stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)