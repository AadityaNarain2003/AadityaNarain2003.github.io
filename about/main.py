"""Builds the portfolio site.

Reads the same config/*.toml files as before (unchanged), plus an optional
content/ folder for prose and the notebook (blog):

    content/home.md            lead text, Early life, Co-curricular life, infobox
    content/notebook/*.md      notes and essays (Markdown with TOML front matter)

Writes index.html, resume.html, research.html, projects.html and notebook/*.html
next to this file. Run:  python main.py            (add --drafts to preview unpublished notes)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date, datetime
from html import escape
from pathlib import Path

import markdown  # type: ignore
import toml  # type: ignore
from jinja2 import Environment, FileSystemLoader  # type: ignore
from markupsafe import Markup  # type: ignore

ROOT = Path(__file__).resolve().parent
CONTENT_DIR = ROOT / "content"
NOTEBOOK_SRC = CONTENT_DIR / "notebook"
NOTEBOOK_OUT = ROOT / "notebook"
TEMPLATES = ROOT / "src" / "templates"

MD_EXTENSIONS = ["footnotes", "toc", "tables", "fenced_code", "sane_lists", "attr_list"]
MD_CONFIG = {"footnotes": {"BACKLINK_TEXT": "↩"}, "toc": {"toc_depth": "2-3"}}

WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:#([^\]|]+))?(?:\|([^\]]+))?\]\]")
FRONT_MATTER = re.compile(r"\A\+\+\+[ \t]*\r?\n(.*?)\r?\n\+\+\+[ \t]*(?:\r?\n|\Z)(.*)\Z", re.S)
MONTH_TYPOS = {"feburary": "february", "febuary": "february"}
SOCIAL_NAMES = {
    "github": "GitHub", "linkedin": "LinkedIn", "instagram": "Instagram",
    "twitter": "Twitter", "x": "X", "youtube": "YouTube", "medium": "Medium",
}
TECH_NAMES = {
    "c": "C", "csharp": "C#", "css": "CSS", "html": "HTML", "javascript": "JavaScript",
    "mongodb": "MongoDB", "mysql": "MySQL", "nextjs": "Next.js", "nodejs": "Node.js",
    "sqlite": "SQLite", "fastapi": "FastAPI",
}


# --------------------------------------------------------------------------
# Config loading: same files, same methods as the previous generator.
# --------------------------------------------------------------------------
class Portfolio:
    def __init__(self):
        self.about_toml = "config/about.toml"
        self.social_toml = "config/social.toml"
        self.doing_toml = "config/doing.toml"
        self.softskills_toml = "config/softskills.toml"
        self.technologies_toml = "config/technologies.toml"
        self.resume_toml = "config/resume.toml"
        self.projects_toml = "config/projects.toml"

    def read_file(self, file_path):
        with open(ROOT / file_path, "r", encoding="utf-8") as file:
            return file.read()

    def write_file(self, file_path, content):
        path = ROOT / file_path
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            file.write(content)

    def load_toml_file(self, file_path):
        return toml.loads(self.read_file(file_path))

    def format_date(self, date_str: str):
        return datetime.strptime(date_str, "%Y-%m-%d").strftime("%b %d, %Y")

    def about(self):
        return self.load_toml_file(self.about_toml)

    def social(self):
        return self.load_toml_file(self.social_toml)

    def doing(self):
        return self.load_toml_file(self.doing_toml)["doing"]

    def softskills(self):
        return self.load_toml_file(self.softskills_toml)

    def technologies(self):
        return self.load_toml_file(self.technologies_toml)

    def resume(self):
        return self.load_toml_file(self.resume_toml)

    def projects(self):
        return self.load_toml_file(self.projects_toml)

    def categories(self):
        seen = []
        for project in self.projects().get("project", []):
            if project["category"] not in seen:
                seen.append(project["category"])
        return seen


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-") or "page"


def parse_month(text: str):
    t = text.strip().lower()
    for bad, good in MONTH_TYPOS.items():
        t = t.replace(bad, good)
    for fmt in ("%B %Y", "%b %Y", "%Y"):
        try:
            return datetime.strptime(t, fmt).date()
        except ValueError:
            continue
    return None


def parse_timeline(text: str):
    """'May 2026 - July 2026' -> (start, end, is_current)."""
    parts = [p for p in re.split(r"\s+[-–—]\s+|\s*[–—]\s*", text or "") if p.strip()]
    start = parse_month(parts[0]) if parts else None
    end_text = parts[1] if len(parts) > 1 else (parts[0] if parts else "")
    current = "present" in end_text.lower()
    end = None if current else (parse_month(end_text) or start)
    return start, end, current


def pretty_timeline(text: str) -> str:
    out = re.sub(r"\s+[-–—]\s+|\s*[–—]\s*", " – ", (text or "").strip())
    for bad, good in MONTH_TYPOS.items():
        out = re.sub(bad, good.title(), out, flags=re.I)
    return out


def to_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str) and value:
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def long_date(value) -> str:
    d = to_date(value)
    return f"{d.day} {d.strftime('%B %Y')}" if d else ""


def asset(path: str, root: str = "") -> str:
    """Config paths are written as ./config/...; make them work from any page depth."""
    if not path:
        return ""
    if re.match(r"^(https?:|mailto:|tel:|#|/)", path):
        return path
    return root + path[2:] if path.startswith("./") else root + path


def read_content(path: Path):
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER.match(text)
    if not match:
        return {}, text
    return toml.loads(match.group(1)), match.group(2)


def first_number(text: str):
    match = re.search(r"\d[\d,]*", text or "")
    return int(match.group().replace(",", "")) if match else 0


def plain_summary(body: str, limit: int = 190) -> str:
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if not block or block.startswith(("#", ">", "|", "```", "[^", "-", "*")):
            continue
        text = WIKILINK.sub(lambda m: (m.group(3) or m.group(1)).strip(), block)
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"\[\^[^\]]+\]|[*_`]", "", text)
        text = " ".join(text.split())
        return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"
    return ""


def script_json(data) -> Markup:
    return Markup(json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


def git(*args):
    try:
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


class History:
    """Edit dates and 'View history' links, taken from git when it is available."""

    def __init__(self, repo_url: str, branch: str):
        self.repo = repo_url.rstrip("/")
        self.branch = branch
        top = git("rev-parse", "--show-toplevel")
        self.top = Path(top) if top else None

    def dates(self, path: Path):
        out = git("log", "--follow", "--format=%cs", "--", str(path)) if path.exists() else None
        return [date.fromisoformat(line) for line in out.splitlines()] if out else []

    def last_edited(self, *paths: Path) -> date:
        found = []
        for p in paths:
            if not p.exists():
                continue
            out = git("log", "-1", "--format=%cs", "--", str(p))
            found.append(date.fromisoformat(out) if out else date.fromtimestamp(p.stat().st_mtime))
        return max(found) if found else date.today()

    def url(self, path: Path):
        if not (self.repo and self.top):
            return None
        try:
            rel = path.resolve().relative_to(self.top).as_posix()
        except ValueError:
            return None
        return f"{self.repo}/commits/{self.branch}/{rel}"


# --------------------------------------------------------------------------
# Notebook: notes + essays with [[wikilinks]], backlinks and previews
# --------------------------------------------------------------------------
class Notebook:
    def __init__(self, folder: Path, history: History, include_drafts: bool = False):
        self.pages = []
        self.lookup = {}
        self.backlinks = {}
        files = sorted(folder.glob("*.md")) if folder.exists() else []
        for path in files:
            meta, body = read_content(path)
            if meta.get("draft") and not include_drafts:
                continue
            slug = meta.get("slug") or slugify(path.stem)
            kind = "essay" if str(meta.get("type", "note")).lower() == "essay" else "note"
            dates = history.dates(path)
            mtime = date.fromtimestamp(path.stat().st_mtime)
            page = {
                "slug": slug,
                "path": path,
                "title": meta.get("title") or path.stem.replace("-", " ").title(),
                "kind": kind,
                "subtitle": meta.get("subtitle", ""),
                "summary": meta.get("summary") or plain_summary(body),
                "status": meta.get("status", "seedling") if kind == "note" else "",
                "topics": list(meta.get("topics", [])),
                "paper": meta.get("paper", ""),
                "date": to_date(meta.get("date")) or (dates[-1] if dates else mtime),
                "updated": to_date(meta.get("updated")) or (dates[0] if dates else mtime),
                "edits": len(dates),
                "read_time": max(1, round(len(re.findall(r"\w+", body)) / 220)),
                "body": body,
                "url": f"notebook/{slug}.html",
                "history": history.url(path),
                "draft": bool(meta.get("draft")),
            }
            self.pages.append(page)
            for key in [slug, page["title"], *meta.get("aliases", [])]:
                self.lookup[slugify(key)] = page

    @property
    def essays(self):
        return sorted((p for p in self.pages if p["kind"] == "essay"), key=lambda p: p["date"], reverse=True)

    @property
    def notes(self):
        return sorted((p for p in self.pages if p["kind"] == "note"), key=lambda p: p["updated"], reverse=True)

    def find(self, title: str):
        return self.lookup.get(slugify(title)) if title else None

    def link(self, text: str, source=None, root: str = "") -> str:
        """Turn [[Page]], [[Page|label]] and [[Page#Section]] into links."""

        def repl(m):
            target, anchor, label = m.group(1).strip(), m.group(2), m.group(3)
            label = (label or target).strip()
            page = self.find(target)
            if not page:
                return f'<span class="wikilink-missing" title="Not written yet">{escape(label)}</span>'
            if source and source["url"] != page["url"]:
                self.backlinks.setdefault(page["slug"], {})[source["url"]] = source
            href = root + page["url"] + (f"#{slugify(anchor)}" if anchor else "")
            return f'<a class="wikilink" href="{href}" data-slug="{page["slug"]}">{escape(label)}</a>'

        return WIKILINK.sub(repl, text)

    def render(self, text: str, source=None, root: str = ""):
        md = markdown.Markdown(extensions=MD_EXTENSIONS, extension_configs=MD_CONFIG)
        html = md.convert(self.link(text, source, root))
        return Markup(html), md.toc_tokens

    def render_inline(self, text: str, source=None, root: str = "") -> Markup:
        html, _ = self.render(str(text), source, root)
        return Markup(re.sub(r"^<p>(.*)</p>$", r"\1", str(html).strip(), flags=re.S))

    def previews(self):
        return {
            p["slug"]: {"t": p["title"], "k": p["kind"], "s": p["status"], "d": p["summary"], "u": p["url"]}
            for p in self.pages
        }


# --------------------------------------------------------------------------
# Site builder
# --------------------------------------------------------------------------
class Site:
    def __init__(self, include_drafts: bool = False):
        self.portfolio = Portfolio()
        self.about = self.portfolio.about()
        self.social = self.portfolio.social()
        self.technologies = self.portfolio.technologies()
        self.resume = self.portfolio.resume()
        self.projects_cfg = self.portfolio.projects()

        home_path = CONTENT_DIR / "home.md"
        self.home_meta, self.home_body = read_content(home_path) if home_path.exists() else ({}, "")
        self.history = History(self.home_meta.get("repo", ""), self.home_meta.get("branch", "main"))
        self.notebook = Notebook(NOTEBOOK_SRC, self.history, include_drafts)

        self.env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True,
                               trim_blocks=True, lstrip_blocks=True)
        self.env.filters["asset"] = asset
        self.env.filters["longdate"] = long_date
        self.env.filters["format_date"] = self.portfolio.format_date

    # ---- data shaping ---------------------------------------------------
    def entries(self, items, key_title="title"):
        out = []
        for item in items:
            start, end, current = parse_timeline(item.get("timeline", ""))
            out.append({
                "id": slugify(item.get(key_title, "")),
                "title": item.get(key_title, "").strip(),
                "when": pretty_timeline(item.get("timeline", "")),
                "text": (item.get("description") or "").strip(),
                "start": start or date.min, "end": end, "current": current,
            })
        return sorted(out, key=lambda e: (e["current"], e["start"]), reverse=True)

    def experience(self):
        teaching, other = [], []
        for e in self.entries(self.resume.get("experience", [])):
            if e["title"].lower().startswith("teaching assistant"):
                course = re.search(r"\(\s*(.+?)\s*\)", e["title"])
                e["course"] = course.group(1) if course else e["title"]
                e["id"] = "ta-" + slugify(e["course"])
                teaching.append(e)
            else:
                other.append(e)
        return other, teaching

    def links(self):
        out = []
        for key, href in self.social.items():
            if isinstance(href, str) and href:
                name = key.replace("logo-", "")
                out.append({"label": SOCIAL_NAMES.get(name, name.title()), "href": href})
        return out

    def cv_path(self):
        return self.home_meta.get("cv", "./config/assets/docs/portfolio.pdf")

    def project_cards(self):
        cards = []
        for p in self.projects_cfg.get("project", []):
            title = p.get("title", "").strip()
            href = p.get("url") or p.get("source") or ""
            cards.append({
                "id": slugify(title), "title": title,
                "category": p.get("category", "Others"), "cat_slug": slugify(p.get("category", "Others")),
                "text": (p.get("description") or "").strip(),
                "href": href,
                "source": p.get("source") if p.get("source") and p.get("source") != href else "",
                "image": p.get("image", ""),
            })
        return cards

    def featured_projects(self, cards):
        wanted = self.home_meta.get("featured", [])
        if not wanted:
            return cards[:6]
        by_title = {slugify(c["title"]): c for c in cards}
        return [by_title[slugify(t)] for t in wanted if slugify(t) in by_title]

    def research(self):
        items = []
        for r in self.resume.get("research", []):
            year = re.search(r"(19|20)\d\d", r.get("conference", ""))
            summary = next((p for p in self.notebook.pages
                            if p["paper"] and slugify(p["paper"]) == slugify(r.get("paper", ""))), None)
            items.append({
                "id": slugify(r.get("paper", "")), "title": r.get("paper", "").strip(),
                "venue": r.get("conference", ""), "year": int(year.group()) if year else 0,
                "pdf": r.get("link", ""), "summary": summary["url"] if summary else "",
            })
        return sorted(items, key=lambda i: i["year"], reverse=True)

    def currently(self, other, teaching):
        if self.home_meta.get("currently"):
            return self.home_meta["currently"]
        cards = [{"label": "Now", "title": e["title"], "detail": e["when"]} for e in other if e["current"]]
        finished = sorted((e for e in other if not e["current"] and e["end"]), key=lambda e: e["end"], reverse=True)
        if finished:
            cards.append({"label": "Recently", "title": finished[0]["title"], "detail": finished[0]["when"]})
        if teaching:
            total = sum(first_number(e["text"]) for e in teaching)
            students = f"{(total // 100) * 100}+ students" if total >= 100 else (f"{total} students" if total else "")
            cards.append({"label": "Teaching", "title": f"TA for {len(teaching)} courses",
                          "detail": " · ".join(x for x in ["IIIT Hyderabad", students] if x)})
        return cards[:3]

    def home(self, root=""):
        nb = self.notebook
        source = {"title": "Main page", "url": "index.html"}
        meta = self.home_meta
        parts = re.split(r"(?m)^##[ \t]+(.+?)[ \t]*#*[ \t]*$", self.home_body)
        lead_md = parts[0].strip() or self.about.get("presentation", "")
        lead_html = str(nb.render(lead_md, source, root)[0])
        first, _, rest = lead_html.partition("</p>")

        other, teaching = self.experience()
        before_ids = meta.get("sections_before", ["early-life"])
        open_ids = meta.get("mobile_open", [])
        before, after = [], []
        for i in range(1, len(parts), 2):
            title = parts[i].strip()
            sid = slugify(title)
            html, _ = nb.render(parts[i + 1], source, root)
            sec = {"id": sid, "title": title, "html": html, "mobile": "open" if sid in open_ids else "closed"}
            (before if sid in before_ids else after).append(sec)

        # Fallbacks built from resume.toml when home.md has no such section
        ids = {s["id"] for s in before + after}
        if "early-life" not in ids:
            schools = [e for e in self.entries(self.resume.get("education", [])) if not e["current"]]
            if schools:
                text = "\n".join(f"- **{e['title']}** ({e['when']}): {e['text']}" for e in reversed(schools))
                before.insert(0, {"id": "early-life", "title": "Early life",
                                  "html": nb.render(text)[0], "mobile": "closed"})
        if "co-curricular-life" not in ids and self.resume.get("extra"):
            text = "\n".join(f"- **{e['title']}** ({e['when']}): {e['text']}"
                             for e in self.entries(self.resume["extra"]))
            after.append({"id": "co-curricular-life", "title": "Co-curricular life",
                          "html": nb.render(text)[0], "mobile": "closed"})

        toc = ([(s["id"], s["title"]) for s in before] + [("now", "Currently"), ("research", "Research"),
               ("projects", "Selected projects")] + [(s["id"], s["title"]) for s in after]
               + [("notebook", "From the notebook")])

        # Infobox
        edu = next((e for e in self.entries(self.resume.get("education", [])) if e["current"]), None)
        if meta.get("infobox"):
            rows = [{"label": r.get("label", ""), "html": nb.render_inline(r.get("value", ""), source, root)}
                    for r in meta["infobox"]]
        else:
            rows = [{"label": "Role", "html": escape(self.about.get("rol", ""))}]
            if edu:
                rows.append({"label": "Education", "html": Markup(f"{escape(edu['title'])}<br><span class=\"muted\">{escape(edu['when'])}</span>")})
            if meta.get("lab"):
                rows.append({"label": "Lab", "html": escape(meta["lab"])})
            if meta.get("fields"):
                rows.append({"label": "Fields", "html": nb.render_inline(" · ".join(f"[[{f}]]" for f in meta["fields"]), source, root)})
            finished = sorted((e for e in other if not e["current"] and e["end"]), key=lambda e: e["end"], reverse=True)
            if finished:
                rows.append({"label": "Recently", "html": escape(finished[0]["title"])})
            if self.about.get("location"):
                rows.append({"label": "Location", "html": escape(self.about["location"])})
        wanted = meta.get("infobox_links", ["GitHub", "LinkedIn"])
        link_bits = [f'<a href="{escape(l["href"])}">{escape(l["label"])}</a>'
                     for l in sorted(self.links(), key=lambda l: wanted.index(l["label"]) if l["label"] in wanted else 99)
                     if l["label"] in wanted]
        link_bits.append(f'<a href="{escape(asset(self.cv_path(), root))}">CV</a>')
        rows.append({"label": "Links", "html": Markup(" · ".join(link_bits))})

        return {
            "tagline": meta.get("tagline", f"From the personal encyclopedia of a {self.about.get('rol', '').lower()}"),
            "photo_caption": meta.get("photo_caption", ""),
            "lead_first": Markup(first + "</p>" if rest or first else ""),
            "lead_rest": Markup(rest),
            "infobox": rows,
            "before": before, "after": after, "toc": toc,
            "currently": self.currently(other, teaching),
        }

    def nav(self, root):
        cv = asset(self.cv_path(), root)
        repo = self.home_meta.get("repo", "")
        tools = [{"id": "cv", "label": "Download CV (PDF)", "href": cv}]
        if repo:
            tools.append({"id": "source", "label": "View source", "href": repo})
        tools.append({"id": "contact", "label": "Contact", "href": f"mailto:{self.about.get('email', '')}"})
        return [
            {"label": "Navigate", "items": [
                {"id": "home", "label": "Main page", "href": root + "index.html"},
                {"id": "resume", "label": "Resume", "href": root + "resume.html"},
                {"id": "research", "label": "Research", "href": root + "research.html"},
                {"id": "projects", "label": "Projects", "href": root + "projects.html"},
                {"id": "teaching", "label": "Teaching", "href": root + "resume.html#teaching"},
                {"id": "extra", "label": "Extra-curricular", "href": root + "resume.html#extra-curricular"},
            ]},
            {"label": "Notebook", "items": [
                {"id": "notes", "label": "Notes", "href": root + "notebook/index.html#notes"},
                {"id": "essays", "label": "Essays", "href": root + "notebook/index.html#essays"},
                {"id": "topics", "label": "All topics", "href": root + "notebook/topics.html"},
                {"id": "random", "label": "Random page", "href": root + "notebook/index.html", "random": True},
            ]},
            {"label": "Tools", "items": tools},
        ]

    def site_data(self, cards, research, other, teaching):
        search = [
            {"t": "Main page", "k": "Page", "u": "index.html"},
            {"t": "Resume", "k": "Page", "u": "resume.html"},
            {"t": "Research", "k": "Page", "u": "research.html"},
            {"t": "Projects", "k": "Page", "u": "projects.html"},
            {"t": "Notebook", "k": "Page", "u": "notebook/index.html"},
        ]
        search += [{"t": p["title"], "k": p["kind"].title(), "u": p["url"]} for p in self.notebook.pages]
        search += [{"t": r["title"], "k": "Paper", "u": f"research.html#{r['id']}"} for r in research]
        search += [{"t": c["title"], "k": "Project", "u": f"projects.html#{c['id']}"} for c in cards]
        search += [{"t": e["title"], "k": "Resume", "u": f"resume.html#{e['id']}"} for e in other + teaching]
        return {
            "search": search,
            "previews": self.notebook.previews(),
            "pages": [p["url"] for p in self.notebook.pages],
        }

    # ---- rendering --------------------------------------------------------
    def build(self):
        cards = self.project_cards()
        research = self.research()
        other, teaching = self.experience()

        # Render notebook bodies first so backlinks are known before pages are written.
        nb = self.notebook
        rendered = {}
        for p in nb.pages:
            html, toc = nb.render(p["body"], {"title": p["title"], "url": p["url"]}, root="../")
            rendered[p["slug"]] = (html, toc)
        home = self.home(root="")

        data = script_json(self.site_data(cards, research, other, teaching))
        links = self.links()
        order = self.home_meta.get("header_links", [l["label"] for l in links])
        header_links = sorted((l for l in links if l["label"] in order), key=lambda l: order.index(l["label"]))
        site = {
            "name": self.about.get("name", ""),
            "short_name": self.home_meta.get("short_name", self.about.get("name", "")),
            "description": self.home_meta.get("description") or plain_summary(self.home_body) or self.about.get("presentation", ""),
            "url": self.home_meta.get("site_url", f"https://{self.about.get('username', '')}.github.io"),
            "email": self.about.get("email", ""),
            "header_links": header_links,
            "links": links,
            "cv": self.cv_path(),
            "repo": self.home_meta.get("repo", ""),
            "analytics_id": self.home_meta.get("analytics_id", "G-PZLP2QFYWB"),
        }
        cfg = ROOT / "config"

        def page(out, template, active, root="", source_paths=(), **ctx):
            paths = [Path(p) for p in source_paths]
            context = {
                "about": self.about, "site": site, "root": root, "active": active,
                "nav": self.nav(root), "site_data": data,
                "edited": ctx.pop("edited", None) or self.history.last_edited(*paths),
                "history_url": ctx.pop("history_url", None) or (self.history.url(paths[0]) if paths else None),
            }
            context.update(ctx)
            self.portfolio.write_file(out, self.env.get_template(template).render(**context))

        page("index.html", "index.jinja", "home", source_paths=[CONTENT_DIR / "home.md", cfg],
             home=home, research=research, featured=self.featured_projects(cards), project_count=len(cards),
             notes=nb.notes[:3], essays=nb.essays[:3])

        page("resume.html", "resume.jinja", "resume", source_paths=[cfg / "resume.toml"],
             education=self.entries(self.resume.get("education", [])),
             experience=other, teaching=teaching,
             extra=self.entries(self.resume.get("extra", [])),
             achievements=self.entries(self.resume.get("achievement", [])),
             courses=list(dict.fromkeys(c["title"].strip() for c in self.resume.get("course", []))),
             languages=self.resume.get("language", []),
             tools=[TECH_NAMES.get(k.lower(), k.title()) for k in self.technologies.get("technologies", {})])

        page("research.html", "research.jinja", "research", source_paths=[cfg / "resume.toml"], research=research)

        cats = [{"label": c, "slug": slugify(c)} for c in self.portfolio.categories()]
        page("projects.html", "projects.jinja", "projects", source_paths=[cfg / "projects.toml"],
             projects=cards, categories=cats)

        # Notebook output folder is fully generated: clear stale pages first.
        NOTEBOOK_OUT.mkdir(exist_ok=True)
        for old in NOTEBOOK_OUT.glob("*.html"):
            old.unlink()

        topics = {}
        for p in nb.pages:
            for t in p["topics"]:
                topics.setdefault(t, []).append(p)
        page("notebook/index.html", "notebook_index.jinja", "notebook", root="../",
             source_paths=[NOTEBOOK_SRC], notes=nb.notes, essays=nb.essays)
        page("notebook/topics.html", "topics.jinja", "topics", root="../", source_paths=[NOTEBOOK_SRC],
             topics=sorted(topics.items(), key=lambda kv: kv[0].lower()))

        essays = nb.essays
        for p in nb.pages:
            html, toc = rendered[p["slug"]]
            prev_page = next_page = None
            if p["kind"] == "essay":
                i = essays.index(p)
                next_page = essays[i - 1] if i > 0 else None
                prev_page = essays[i + 1] if i + 1 < len(essays) else None
            paper = next((r for r in research if p["paper"] and slugify(r["title"]) == slugify(p["paper"])), None)
            page(f"notebook/{p['slug']}.html", "note.jinja", "essays" if p["kind"] == "essay" else "notes",
                 root="../", edited=p["updated"], history_url=p["history"],
                 note=p, body=html, toc=toc, paper=paper,
                 backlinks=list(nb.backlinks.get(p["slug"], {}).values()),
                 prev_page=prev_page, next_page=next_page)

        print(f"Built {4 + 2 + len(nb.pages)} pages ({len(nb.essays)} essays, {len(nb.notes)} notes).")


if __name__ == "__main__":
    # python main.py           -> published notes only
    # python main.py --drafts  -> also builds notes marked draft = true (for previewing)
    Site(include_drafts="--drafts" in sys.argv).build()
