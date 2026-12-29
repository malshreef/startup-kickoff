#!/usr/bin/env python3
"""Builds an agent team, working rules and starting folders from .startup-kickoff/config.json.

  startup_kickoff.py init  DIR   write a starter config to fill in
  startup_kickoff.py plan  DIR   show the team and the files, change nothing
  startup_kickoff.py build DIR   write the files; never overwrites a file you edited

Needs Python 3.9 or later and nothing else.
"""
import argparse
import hashlib
import json
import re
import sys
from html import escape
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
TEMPLATES = PLUGIN / "templates"
STATE = ".startup-kickoff"

STARTER = {
    "version": 1,
    "project": {
        "name": "",
        "pitch": "",
        "founder": "",
        "domain": "",
        "languages": ["English"],
        "rtl": False,
        "key": "APP",
    },
    "surfaces": ["web"],
    "mobile": {"tech": "", "platforms": ["ios", "android"]},
    "team": {"design": "none", "devops": "none", "data": "none", "ai": False, "monitoring": False},
    "roles": {"add": [], "remove": []},
    "environments": ["production"],
    "tracker": "files",
    "sprint": {"days": 7},
    "cloud": "",
    "interview": {"mode": ""},
    "parameters": {},
}

# What the start skill asks about. Default mode asks MAIN, detailed mode asks both.
MAIN = {
    "customer": "Customer", "first_version": "First version", "surfaces": "What people use", "languages": "Languages and market",
    "team_size": "Team size", "mobile_tech": "Phone app technology", "monitoring": "Daily check after launch", "tracker": "Work tracking",
    "cloud": "Hosting", "shape": "System shape", "environments": "Environments", "budget": "Monthly hosting budget",
}
DETAIL = {
    "evidence": "Evidence for the problem", "out_of_scope": "Not in the first version", "business_model": "Business model", "deadline": "First real user",
    "design": "Design and UX", "devops": "DevOps", "data": "Data team", "ai": "AI in the product",
    "personal_data": "Personal data", "regulation": "Regulation and contracts", "data_location": "Data location", "worst_failure": "Worst failure",
    "stack": "Languages and frameworks", "sign_in": "Sign-in", "integrations": "Connections", "scale": "Expected users",
    "sprint": "Sprints and progress reports", "mobile_platforms": "Phone platforms", "mobile_device": "Offline and device features",
}
PHONE_ONLY = {"mobile_tech", "mobile_platforms", "mobile_device"}
MODES = ["default", "detailed", "assume"]
SPRINTS = [0, 7, 14]  # days; 0 means no sprints
FROM = {"founder": "You", "delegated": "Claude, at your request", "assumed": "Claude (assumed)"}

CHOICES = {
    "surfaces": ["web", "admin", "mobile", "api", "cli"],
    "platforms": ["ios", "android"],
    "design": ["none", "one", "full"],
    "devops": ["none", "one", "full"],
    "data": ["none", "analyst", "full"],
    "tracker": ["files", "github", "jira", "jira-confluence"],
    "mobile tech": ["flutter", "react-native", "native", "kotlin-multiplatform"],
}

MOBILE = {
    "flutter": ("Flutter", "One Flutter codebase for every platform. Write platform code only where Flutter or a maintained package cannot do it.", "`flutter analyze` and the tests"),
    "react-native": ("React Native", "One React Native codebase in TypeScript for every platform. Write native modules only where no maintained package does the job.", "the type check, the linter and the tests"),
    "native": ("native Swift and Kotlin", "A separate native app for each platform: SwiftUI on iOS, Jetpack Compose on Android. Keep behaviour and wording the same on both, and share contracts, not code.", "each platform's linter and tests"),
    "kotlin-multiplatform": ("Kotlin Multiplatform", "Share logic in Kotlin Multiplatform. Follow the architect's ADR on whether the interface is shared or native on each platform.", "the linter and the tests on every target"),
}

# name: (title, group, one line for the chart, why it is here)
ROLES = {
    "product-designer": ("Product designer", "Design", "Flows, wording and screens", "one person covers flows and screens"),
    "ux-designer": ("UX designer", "Design", "Flows, wording and states", "flows get their own owner"),
    "ui-designer": ("UI designer", "Design", "Design system and screens", "the visual system gets its own owner"),
    "architect": ("Architect", "Build", "Plans, contracts and reviews", "core role"),
    "backend-engineer": ("Backend engineer", "Build", "Logic, storage and APIs", "core role"),
    "web-developer": ("Web developer", "Build", "Web interface", "the project has a web interface"),
    "mobile-developer": ("Mobile developer", "Build", "Phone app", "the project has a phone app"),
    "ai-engineer": ("AI engineer", "Build", "Prompts, models and evals", "the product relies on an AI model"),
    "product-analyst": ("Product analyst", "Data", "Metrics and tracking plan", "decisions should rest on measured use"),
    "data-engineer": ("Data engineer", "Data", "Events and analytics store", "tracking and analysis need building"),
    "devops-engineer": ("DevOps engineer", "DevOps", "Environments and pipeline", "environments and deployment need an owner"),
    "release-engineer": ("Release engineer", "DevOps", "Moves releases to production", "releases need their own owner"),
    "reliability-engineer": ("Reliability engineer", "DevOps", "Alerts, backups and recovery", "production has to be watched and recoverable"),
    "qa-engineer": ("QA engineer", "Check", "Tests and verification", "core role"),
    "domain-expert": ("Domain expert", "Check", "Is it right for the field?", "core role"),
    "security-reviewer": ("Security reviewer", "Check", "Privacy, access and abuse", "core role"),
    "production-monitor": ("Production monitor", "After go-live", "Daily bugs and ideas report", "you asked for a watch after launch"),
}
GROUPS = ["Design", "Build", "Data", "DevOps", "Check", "After go-live"]
COLOURS = {
    "Design": "#9d4edd", "Build": "#2563eb", "Data": "#0f766e",
    "DevOps": "#b45309", "Check": "#be123c", "After go-live": "#475569",
}
BUILDERS = ["backend-engineer", "web-developer", "mobile-developer", "ai-engineer"]
LATER = {
    "product-designer": "the first screens that customers will see",
    "web-developer": "you add a web interface",
    "mobile-developer": "you add a phone app",
    "ai-engineer": "a feature depends on an AI model's answers",
    "product-analyst": "real users arrive and you need to choose between features",
    "data-engineer": "questions about usage become too heavy for the live database",
    "devops-engineer": "you need a second environment, or deploying by hand starts to hurt",
    "release-engineer": "releases reach app stores, or a bad release would cost customers",
    "reliability-engineer": "people depend on the product every day",
    "production-monitor": "the product is live",
}


class ConfigError(Exception):
    pass


# ---------------------------------------------------------------- config

def merged(base, given, where="config"):
    """Fills in missing keys and refuses unknown ones, so a typo is never ignored."""
    if not isinstance(given, dict):
        raise ConfigError(f"{where} must be an object")
    unknown = set(given) - set(base)
    if unknown:
        raise ConfigError(f"{where}: unknown {', '.join(sorted(unknown))}")
    out = {}
    for key, default in base.items():
        value = given.get(key, default)
        if isinstance(default, dict):
            value = merged(default, value, f"{where}.{key}")
        elif isinstance(default, list):
            if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
                raise ConfigError(f"{where}.{key} must be a list of texts")
        elif type(value) is not type(default):
            raise ConfigError(f"{where}.{key} must be {'true or false' if isinstance(default, bool) else type(default).__name__}")
        elif isinstance(value, str):
            value = " ".join(value.split())
        out[key] = value
    return out


def check(config):
    if not isinstance(config, dict):
        raise ConfigError("config must be an object")
    parameters = config.get("parameters", {})
    cfg = merged(STARTER, {k: v for k, v in config.items() if k != "parameters"})
    # A project started before 0.3 has no sprint setting, and nobody was asked about one.
    cfg["parameters"], errors = check_parameters(parameters, cfg, set() if "sprint" in config else {"sprint"})

    def one_of(label, value, options):
        if value not in options:
            errors.append(f"{label}: {value!r} is not one of {', '.join(options)}")

    if cfg["version"] != 1:
        errors.append("version must be 1")
    for key in ("name", "pitch", "founder", "domain"):
        if not cfg["project"][key]:
            errors.append(f"project.{key} is missing")
    if not re.fullmatch(r"[A-Z][A-Z0-9]{1,9}", cfg["project"]["key"]):
        errors.append("project.key must be 2 to 10 capital letters or digits, starting with a letter")
    if not cfg["project"]["languages"]:
        errors.append("project.languages needs at least one language")
    if not cfg["surfaces"]:
        errors.append("surfaces needs at least one entry")
    for s in cfg["surfaces"]:
        one_of("surfaces", s, CHOICES["surfaces"])
    if "mobile" in cfg["surfaces"]:
        one_of("mobile.tech", cfg["mobile"]["tech"], CHOICES["mobile tech"])
        if not cfg["mobile"]["platforms"]:
            errors.append("mobile.platforms needs at least one entry")
        for p in cfg["mobile"]["platforms"]:
            one_of("mobile.platforms", p, CHOICES["platforms"])
    for key in ("design", "devops", "data"):
        one_of(f"team.{key}", cfg["team"][key], CHOICES[key])
    one_of("tracker", cfg["tracker"], CHOICES["tracker"])
    if cfg["sprint"]["days"] not in SPRINTS:
        errors.append(f"sprint.days: {cfg['sprint']['days']} is not one of {', '.join(map(str, SPRINTS))}")
    envs = [e.strip().lower() for e in cfg["environments"]]
    if not envs or not all(envs) or len(set(envs)) != len(envs) or envs[-1] != "production":
        errors.append("environments must be different names, ending with production")
    cfg["environments"] = envs
    for key in ("add", "remove"):
        for r in cfg["roles"][key]:
            one_of(f"roles.{key}", r, list(ROLES))
    if errors:
        raise ConfigError("\n".join(errors))
    return cfg


def check_parameters(given, cfg, optional=frozenset()):
    """Makes sure the founder was really asked what the chosen mode promises to ask."""
    mode, errors, out = cfg["interview"]["mode"], [], {}
    if mode and mode not in MODES:
        errors.append(f"interview.mode: {mode!r} is not one of {', '.join(MODES)}")
    names = {**MAIN, **DETAIL}
    if not isinstance(given, dict):
        return out, errors + ["parameters must be an object"]
    for name, entry in given.items():
        if name not in names:
            errors.append(f"parameters: unknown {name}")
        elif (not isinstance(entry, dict) or set(entry) != {"value", "from"} or not isinstance(entry["value"], str)
              or not entry["value"].strip() or entry["from"] not in FROM):
            errors.append(f"parameters.{name} needs a value text and a from that is one of {', '.join(FROM)}")
        else:
            out[name] = {"value": " ".join(entry["value"].split()), "from": entry["from"]}
    if mode in MODES:
        must_have = {"default": MAIN, "detailed": names, "assume": names}[mode]
        for name in must_have:
            if name in PHONE_ONLY and "mobile" not in cfg["surfaces"]:
                continue
            if name in optional and name not in given:
                continue
            if name not in given:
                errors.append(f"parameters.{name} is missing" + ("" if mode == "assume" else f"; {mode} mode has to ask the founder"))
            elif mode != "assume" and name in out and out[name]["from"] == "assumed":
                errors.append(f"parameters.{name} was assumed, but {mode} mode has to ask the founder")
    return out, errors


def parameters_page(cfg):
    """What was decided at the start, and by whom."""
    names = {**MAIN, **DETAIL}
    rows = [(names[n], cfg["parameters"][n]) for n in names if n in cfg["parameters"]]
    out = [f"# {cfg['project']['name']}: starting parameters", "",
           "What was chosen when the project started, and by whom. Check the assumed ones first; they are guesses.", "",
           "| Parameter | Value | Chosen by |", "| --- | --- | --- |"]
    out += [f"| {title} | {p['value'].replace('|', '/')} | {FROM[p['from']]} |" for title, p in rows]
    out += ["", "To change one, tell Claude which and why. The settings are in `.startup-kickoff/config.json`.", ""]
    return "\n".join(out)


def pick_roles(cfg):
    team, surfaces = cfg["team"], cfg["surfaces"]
    roles = {"architect", "backend-engineer", "qa-engineer", "domain-expert", "security-reviewer"}
    if "web" in surfaces or "admin" in surfaces:
        roles.add("web-developer")
    if "mobile" in surfaces:
        roles.add("mobile-developer")
    roles |= {"one": {"product-designer"}, "full": {"ux-designer", "ui-designer"}}.get(team["design"], set())
    roles |= {"one": {"devops-engineer"}, "full": {"devops-engineer", "release-engineer", "reliability-engineer"}}.get(team["devops"], set())
    roles |= {"analyst": {"product-analyst"}, "full": {"product-analyst", "data-engineer"}}.get(team["data"], set())
    if team["ai"]:
        roles.add("ai-engineer")
    if team["monitoring"]:
        roles.add("production-monitor")
    roles |= set(cfg["roles"]["add"])
    roles -= set(cfg["roles"]["remove"])

    if not roles & set(BUILDERS):
        raise ConfigError("The team needs at least one role that builds")
    if "qa-engineer" not in roles or "architect" not in roles:
        raise ConfigError("qa-engineer and architect cannot be removed: every story needs a test and a review by someone who did not build it")
    if "product-designer" in roles and roles & {"ux-designer", "ui-designer"}:
        raise ConfigError("Choose either product-designer, or ux-designer and ui-designer")
    if len(roles & {"ux-designer", "ui-designer"}) == 1:
        raise ConfigError("ux-designer and ui-designer work as a pair; for one designer use product-designer")
    if "data-engineer" in roles and "product-analyst" not in roles:
        raise ConfigError("data-engineer builds from the product-analyst's tracking plan, so add product-analyst")
    if "mobile-developer" in roles and "mobile" not in surfaces:
        raise ConfigError("mobile-developer needs mobile in surfaces")
    if "web-developer" in roles and not {"web", "admin"} & set(surfaces):
        raise ConfigError("web-developer needs web or admin in surfaces")
    if roles & {"product-designer", "ux-designer"} and not {"web", "admin", "mobile"} & set(surfaces):
        raise ConfigError("A designer needs a screen to design: add web, admin or mobile to surfaces, or set team.design to none")
    return [r for r in ROLES if r in roles]


# ---------------------------------------------------------------- templates

TOKEN = re.compile(r"(\{\{[^{}]+\}\})")


def render(text, values, facts):
    """{{name}}, and {{#if a|b}} … {{else}} … {{/if}}. '!' negates. Unknown names are errors."""
    # A block tag alone on its line leaves no empty line behind.
    text = re.sub(r"^[ \t]*(\{\{(?:#if [^{}]+|else|/if)\}\})[ \t]*\n", r"\1", text, flags=re.M)
    out, stack = [], []
    for part in TOKEN.split(text):
        tag = part[2:-2].strip() if part.startswith("{{") and part.endswith("}}") else None
        if tag is None:
            if all(stack):
                out.append(part)
        elif tag.startswith("#if "):
            stack.append(any(holds(name.strip(), facts) for name in tag[4:].split("|")))
        elif tag == "else":
            stack[-1] = not stack[-1]
        elif tag == "/if":
            stack.pop()
        elif all(stack):
            out.append(str(values[tag]))
    if stack:
        raise ValueError("unclosed {{#if}}")
    return renumber("".join(out))


def renumber(text):
    """Closes the gaps that left-out steps leave in numbered lists."""
    lines, n = [], 0
    for line in text.split("\n"):
        step = re.match(r"\d+\. ", line)
        if step:
            n += 1
            line = f"{n}. {line[step.end():]}"
        elif line and not line.startswith(" "):
            n = 0
        lines.append(line)
    return "\n".join(lines)


def holds(name, facts):
    negated = name.startswith("!")
    name = name.lstrip("!")
    if name not in KNOWN_FACTS:
        raise KeyError(f"unknown condition {name}")
    return (name in facts) != negated


KNOWN_FACTS = (
    set(ROLES) | set(CHOICES["surfaces"])
    | {"screens", "design", "staged", "rtl", "ios", "stores", "jira", "confluence", "github", "files", "sprints"}
)


def first(roles, *names):
    """The first of these roles that is on the team, so every duty has an owner."""
    for name in (*names, *BUILDERS):
        if name in roles:
            return name
    raise ConfigError("The team needs at least one role that builds")


def owned_paths(cfg, roles):
    """Path, owner and purpose. Every path has exactly one owner."""
    s = cfg["surfaces"]
    backend = first(roles, "backend-engineer")
    devops = first(roles, "devops-engineer")
    rows = [("docs/adr/", "architect", "decisions that are costly to reverse"),
            ("docs/architecture/", "architect", "how the system fits together"),
            ("docs/contracts/", "architect", "interfaces between the parts")]
    if "ux-designer" in roles:
        rows += [("docs/design/ux/", "ux-designer", "flows, states and wording"),
                 ("docs/design/ui/", "ui-designer", "design system and screens")]
    elif "product-designer" in roles:
        rows += [("docs/design/", "product-designer", "flows, wording, design system and screens")]
    if "mobile" in s:
        rows += [("apps/mobile/", first(roles, "mobile-developer"), "the phone app and its own tests")]
    if "web" in s:
        rows += [("apps/web/", first(roles, "web-developer"), "the web app and its own tests")]
    if "admin" in s:
        rows += [("apps/admin/", first(roles, "web-developer"), "the internal admin site and its own tests")]
    if "cli" in s:
        rows += [("apps/cli/", backend, "the command line tool and its own tests")]
    rows += [("server/", backend, "business logic, storage and APIs, with unit tests")]
    if "ai-engineer" in roles:
        rows += [("ai/", "ai-engineer", "prompts, model calls and evaluation sets")]
    if "data-engineer" in roles:
        rows += [("data/", "data-engineer", "event collection, analytics store and quality checks")]
    if "product-analyst" in roles:
        rows += [("docs/data/", "product-analyst", "tracking plans, metrics and insights")]
    rows += [("infra/", devops, "environments described in code"),
             (".github/", devops, "automated checks and deployment")]
    if "reliability-engineer" in roles:
        rows += [("infra/monitoring/", "reliability-engineer", "dashboards and alerts"),
                 ("docs/runbooks/", "reliability-engineer", "what to do when something breaks")]
    rows += [("docs/release/", first(roles, "release-engineer", "devops-engineer"), "release notes and rollback steps"),
             ("tests/acceptance/", "qa-engineer", "one test per acceptance criterion"),
             ("tests/fixtures/", "qa-engineer", "sample data without real people")]
    if "domain-expert" in roles:
        rows += [("docs/domain/", "domain-expert", "rules of the field, with sources")]
    if "production-monitor" in roles:
        rows += [("docs/monitoring/", "production-monitor", "daily production reports")]
    if cfg["sprint"]["days"]:
        rows += [("docs/sprints/", "product-manager", "sprint plan, progress page and reports")]
    rows += [("epics/", "product-manager", "live state and evidence of each epic"),
             ("docs/PRD.md", "product-manager", "the product"),
             ("docs/backlog.csv", "product-manager", "epics, stories and acceptance criteria")]
    return rows


def required_checks(roles):
    extra = []
    if {"product-designer", "ux-designer"} & set(roles):
        extra.append("design")
    if "product-analyst" in roles:
        extra.append("data")
    if "domain-expert" in roles:
        extra.append("domain")
    if "security-reviewer" in roles:
        extra.append("security")
    return extra + ["accept"]


def context(cfg, roles):
    p, s, envs = cfg["project"], cfg["surfaces"], cfg["environments"]
    facts = set(roles) | set(s) | {cfg["tracker"].split("-")[0]}
    if {"web", "admin", "mobile"} & set(s):
        facts.add("screens")
    if {"product-designer", "ux-designer"} & set(roles):
        facts.add("design")
    if len(envs) > 1:
        facts.add("staged")
    if cfg["sprint"]["days"]:
        facts.add("sprints")
    if p["rtl"]:
        facts.add("rtl")
    if cfg["tracker"] == "jira-confluence":
        facts.add("confluence")
    if "mobile" in s:
        facts.add("stores")
        if "ios" in cfg["mobile"]["platforms"]:
            facts.add("ios")
    tech, rule, checks = MOBILE.get(cfg["mobile"]["tech"], ("", "", ""))
    owned = {}
    for path, owner, _ in owned_paths(cfg, roles):
        owned.setdefault(owner, []).append(f"`{path}`")
    builders = [r for r in roles if r in BUILDERS + ["data-engineer", "devops-engineer", "reliability-engineer"]]
    platform_names = {"ios": "iPhone", "android": "Android"}
    values = {
        "product": p["name"], "pitch": p["pitch"].rstrip("."), "founder": p["founder"], "domain": p["domain"], "key": p["key"],
        # Quoted, because the founder's own words may contain a colon or a hash.
        "domain_description": json.dumps(f"Checks that what the product says and does is right for {p['domain']}. Use on stories flagged domain.", ensure_ascii=False)[1:-1],
        "languages": " and ".join(p["languages"]),
        "cloud": cfg["cloud"] or "not chosen yet",
        "mobile_tech": tech, "mobile_rule": rule, "mobile_checks": checks,
        "platforms": " and ".join(platform_names[x] for x in cfg["mobile"]["platforms"]),
        "env_first": envs[0], "env_before_prod": envs[-2] if len(envs) > 1 else envs[0],
        "env_list": ", ".join(envs[:-1]) + (" and " if len(envs) > 1 else "") + envs[-1],
        "env_count": len(envs),
        "sprint_days": cfg["sprint"]["days"],
        "sprint_length": {7: "one week, weekend included", 14: "two weeks, weekends included"}.get(cfg["sprint"]["days"], ""),
        "agents": ", ".join(roles),
        "builders": ", ".join(f"**{b}**" for b in builders),
        "infra_owner": first(roles, "devops-engineer"),
        "release_owner": first(roles, "release-engineer", "devops-engineer"),
        "monitoring_owner": first(roles, "reliability-engineer", "devops-engineer"),
        "events_owner": first(roles, "data-engineer"),
        "flow_owner": first(roles, "ux-designer", "product-designer"),
        "screen_owner": first(roles, "ui-designer", "product-designer"),
        "extra_checks": ", ".join(f"`{c}`" for c in required_checks(roles)) or "none",
        "ownership": "\n".join(["| Path | Owner | What it holds |", "| --- | --- | --- |"]
                               + [f"| `{a}` | {b} | {c} |" for a, b, c in owned_paths(cfg, roles)]),
    }
    for role in roles:
        values[f"paths:{role}"] = ", ".join(owned.get(role, []))
    return values, facts


# ---------------------------------------------------------------- team picture and page

def chart(cfg, roles):
    """The team as an SVG that reads on light and dark pages."""
    groups = [(g, [r for r in roles if ROLES[r][1] == g]) for g in GROUPS]
    groups = [(g, rs) for g, rs in groups if rs]
    col, gap, card, margin = 214, 18, 62, 36
    width = max(len(groups) * col + (len(groups) - 1) * gap + 2 * margin, 620)
    left = (width - (len(groups) * col + (len(groups) - 1) * gap)) / 2
    rows = max(len(rs) for _, rs in groups)
    top = 296
    height = top + 44 + rows * (card + 10) + margin
    mid = width / 2
    name = cfg["project"]["name"]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:g} {height:g}" width="{width:g}" height="{height:g}" '
        'font-family="system-ui, -apple-system, Segoe UI, Noto Sans, Noto Sans Arabic, Tahoma, Arial, sans-serif" role="img" aria-labelledby="t">',
        f'<title id="t">{escape(name)}: the agent team</title>',
        f'<rect width="{width:g}" height="{height:g}" rx="16" fill="#f8fafc"/>',
        text(mid, 40, clip(name, 48), 20, "#0f172a", 700, "middle"),
    ]
    boss = [("Founder", clip(cfg["project"]["founder"], 28), 62, "#0f172a"), ("Product manager", "Runs one epic until it is finished", 156, "#334155")]
    for title, sub, y, fill in boss:
        out += [f'<rect x="{mid - 140:g}" y="{y}" width="280" height="58" rx="12" fill="{fill}"/>',
                text(mid, y + 25, title, 16, "#ffffff", 700, "middle"),
                text(mid, y + 44, sub, 12.5, "#e2e8f0", 400, "middle")]
    line = 'stroke="#94a3b8" stroke-width="2" fill="none"'
    out.append(f'<path d="M{mid:g} 120V156M{mid:g} 214V252" {line}/>')
    centres = [left + i * (col + gap) + col / 2 for i in range(len(groups))]
    if len(centres) > 1:
        out.append(f'<path d="M{centres[0]:g} 252H{centres[-1]:g}" {line}/>')
    for (group, members), centre in zip(groups, centres):
        x, colour = centre - col / 2, COLOURS[group]
        out += [f'<path d="M{centre:g} 252V{top}" {line}/>',
                f'<rect x="{x:g}" y="{top}" width="{col}" height="32" rx="8" fill="{colour}"/>',
                text(centre, top + 21, group, 14, "#ffffff", 700, "middle")]
        for i, role in enumerate(members):
            y = top + 44 + i * (card + 10)
            out += [f'<rect x="{x:g}" y="{y}" width="{col}" height="{card}" rx="10" fill="#ffffff" stroke="{colour}" stroke-opacity="0.45"/>',
                    text(x + 14, y + 26, label(cfg, role), 14.5, "#0f172a", 650),
                    text(x + 14, y + 45, ROLES[role][2], 12, "#475569", 400)]
    return "\n".join(out + ["</svg>"]) + "\n"


def text(x, y, value, size, fill, weight, anchor="start"):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(value)}</text>'


def clip(value, limit):
    return value if len(value) <= limit else value[: limit - 1].rstrip() + "…"


def label(cfg, role):
    if role == "mobile-developer":
        short = {"flutter": "Flutter", "react-native": "React Native", "native": "Native", "kotlin-multiplatform": "Kotlin"}
        return f"{short[cfg['mobile']['tech']]} developer"
    return ROLES[role][0]


def team_page(cfg, roles):
    p = cfg["project"]
    owned = {}
    for path, owner, _ in owned_paths(cfg, roles):
        owned.setdefault(owner, []).append(f"`{path}`")
    out = [f"# The {p['name']} team", "", f"![Team structure: the founder, the product manager, and {len(roles)} specialists](team.svg)", "",
           f"{p['founder']} is the founder and decides scope, spending and production releases. The product manager runs one epic at a time and directs the {len(roles)} specialists below. "
           "Nobody approves their own work: whoever builds a story is never the one who checks it.", "",
           "## Who does what", ""]
    for group in GROUPS:
        members = [r for r in roles if ROLES[r][1] == group]
        if not members:
            continue
        out += [f"### {group}", "", "| Role | Does | Works in | Why it is on this team |", "| --- | --- | --- | --- |"]
        for r in members:
            out.append(f"| [{label(cfg, r)}](../../.claude/agents/{r}.md) | {ROLES[r][2]} | {', '.join(owned.get(r, [])) or 'read-only'} | {ROLES[r][3][0].upper() + ROLES[r][3][1:]} |")
        out.append("")
    checks = ["`qa`: the tests pass and QA tried to break it", "`review`: the architect read the change"]
    words = {"design": "`design`: the built screens match the design", "data": "`data`: the planned events arrive correctly",
             "domain": f"`domain`: the domain expert agrees it is right for {p['domain']}", "security": "`security`: no path exposes data or access",
             "accept": "`accept`: you tried it and accepted it yourself"}
    checks += [words[c] + " (only on stories that need it)" for c in required_checks(roles)]
    out += ["## When a story counts as done", ""] + [f"- {c}" for c in checks] + ["- The code is merged into the main branch", "", "Until then it is in review, however finished it looks.", ""]
    if cfg["sprint"]["days"]:
        out += ["## How you follow progress", "",
                f"Work runs in sprints of {'one week' if cfg['sprint']['days'] == 7 else 'two weeks'}. `docs/sprints/PROGRESS.md` shows what is done, in progress, held up and waiting for you. "
                "Each sprint ends with a one-page report. Ask for either with `/sprint`.", ""]
    envs = cfg["environments"]
    if len(envs) > 1:
        out += ["## How work reaches users", "",
                f"Merging an epic sends it to {envs[0]}. " + (f"It then moves through {' and '.join(envs[1:-1])}. " if len(envs) > 2 else "")
                + "Each production release needs the founder's separate approval.", ""]
    waiting = []
    for role, when in LATER.items():
        if role in roles or (role == "product-designer" and "ux-designer" in roles):
            continue
        waiting.append(f"| {ROLES[role][0]} | {when} |")
    if waiting:
        out += ["## Roles left out for now", "", "| Role | Add it when |", "| --- | --- |", *waiting, ""]
    out += ["## Change the team", "", "Run `/startup-kickoff:team` again and say what changed. Files you edited by hand are never overwritten.", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- files

def make_files(cfg):
    roles = pick_roles(cfg)
    values, facts = context(cfg, roles)

    def template(path):
        return render((TEMPLATES / path).read_text(encoding="utf-8"), values, facts)

    files = {"CLAUDE.md": template("CLAUDE.md"), ".claude/agents/product-manager.md": template("agents/product-manager.md")}
    for role in roles:
        files[f".claude/agents/{role}.md"] = template(f"agents/{role}.md")
    files[".claude/skills/run-epic/SKILL.md"] = template("skills/run-epic/SKILL.md")
    if "production-monitor" in roles:
        files[".claude/skills/monitor-production/SKILL.md"] = template("skills/monitor-production/SKILL.md")
    checks = json.dumps(required_checks(roles))
    files["tools/epic.py"] = (TEMPLATES / "tools/epic.py").read_text(encoding="utf-8").replace('["design", "data", "domain", "security", "accept"]', checks)
    if cfg["sprint"]["days"]:
        files[".claude/skills/sprint/SKILL.md"] = template("skills/sprint/SKILL.md")
        files["tools/sprint.py"] = (TEMPLATES / "tools/sprint.py").read_text(encoding="utf-8").replace("DAYS = 7", f"DAYS = {cfg['sprint']['days']}")
    files["docs/team/TEAM.md"] = team_page(cfg, roles)
    files["docs/team/team.svg"] = chart(cfg, roles)
    if cfg["parameters"]:
        files["docs/PARAMETERS.md"] = parameters_page(cfg)
    for path, owner, purpose in owned_paths(cfg, roles):
        if path.endswith("/") and path != ".github/":
            files[f"{path}README.md"] = f"# {path.rstrip('/')}\n\n{purpose[0].upper() + purpose[1:]}. Owner: {owner}.\n"
    return roles, files


def digest(content):
    """Line endings are ignored, because git may change them on Windows."""
    return hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest()


def compare(root, files):
    """Sorts every file into new, update, same, yours (edited by hand, so left alone) or remove."""
    manifest = root / STATE / "manifest.json"
    known = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    result = {k: [] for k in ("new", "update", "same", "yours", "remove")}
    for path, content in files.items():
        target = root / path
        if not target.exists():
            result["new"].append(path)
            continue
        current = digest(target.read_bytes())
        if current == digest(content.encode()):
            result["same"].append(path)
        elif current == known.get(path):
            result["update"].append(path)
        else:
            result["yours"].append(path)
    for path, old in known.items():
        target = root / path
        if path not in files and target.exists():
            result["remove" if digest(target.read_bytes()) == old else "yours"].append(path)
    return result, known


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode("utf-8"))


def build(root, files):
    result, known = compare(root, files)
    for path in result["new"] + result["update"]:
        write(root / path, files[path])
    for path in result["remove"]:
        (root / path).unlink()
    pending = []
    for path in result["yours"]:
        if path in files:
            write(root / STATE / "pending" / path, files[path])
            pending.append(path)
    hashes = {p: digest(c.encode()) for p, c in files.items() if p not in result["yours"]}
    hashes.update({p: known[p] for p in result["yours"] if p in known})
    write(root / STATE / "manifest.json", json.dumps(hashes, indent=2, sort_keys=True) + "\n")
    return result, pending


def load_config(root):
    path = root / STATE / "config.json"
    if not path.exists():
        raise ConfigError(f"{path} does not exist; run init first")
    try:
        return check(json.loads(path.read_text(encoding="utf-8-sig")))
    except json.JSONDecodeError as e:
        raise ConfigError(f"{path} is not valid JSON: {e}") from e


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["init", "plan", "build"])
    parser.add_argument("dir", type=Path)
    parser.add_argument("--mode", choices=MODES, default="", help="with init: how the founder was interviewed")
    args = parser.parse_args()
    root = args.dir.resolve()
    if not root.is_dir():
        sys.exit(f"{root} is not a folder")
    if args.command == "init":
        path = root / STATE / "config.json"
        if path.exists():
            sys.exit(f"{path} already exists; edit it instead")
        write(path, json.dumps({**STARTER, "interview": {"mode": args.mode}}, indent=2, ensure_ascii=False) + "\n")
        print(f"Wrote {path}\nAllowed values: {json.dumps(CHOICES)}\nsprint.days takes: {', '.join(map(str, SPRINTS))} (0 means no sprints)\nroles.add and roles.remove take: {', '.join(ROLES)}")
        if args.mode:
            asked = {"default": "the first list was asked; include the second where you have a value", "detailed": "both lists were asked", "assume": "fill in both lists"}
            print(f"parameters, main: {', '.join(MAIN)}\nparameters, detail: {', '.join(DETAIL)}\nIn {args.mode} mode {asked[args.mode]}.")
        return
    try:
        cfg = load_config(root)
        roles, files = make_files(cfg)
    except ConfigError as e:
        sys.exit(f"The config needs fixing:\n{e}")

    print(f"{cfg['project']['name']}: product manager and {len(roles)} specialists")
    for group in GROUPS:
        members = [label(cfg, r) for r in roles if ROLES[r][1] == group]
        if members:
            print(f"  {group}: {', '.join(members)}")
    if args.command == "plan":
        result, _ = compare(root, files)
        pending = []
        print("\nNothing has been written yet.")
    else:
        result, pending = build(root, files)
    names = {"new": "new", "update": "updated", "same": "unchanged", "yours": "edited by you, left alone", "remove": "no longer needed, removed"}
    for key, title in names.items():
        if result[key]:
            print(f"\n{title} ({len(result[key])})")
            if key != "same":
                print("\n".join(f"  {p}" for p in result[key]))
    if pending:
        print(f"\nThe new versions of files you edited are in {STATE}/pending/. Merge what you want, then delete that folder.")


if __name__ == "__main__":
    main()
