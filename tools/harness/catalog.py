"""Workspace navigation. Only indexed project areas are searched."""
import re
from pathlib import Path


def require_file(base, relative):
    target = base / relative
    if Path(relative).is_absolute() or not target.resolve().is_relative_to(base.resolve()):
        raise ValueError(f"path escapes {base.name}: {relative}")
    if not target.is_file():
        raise ValueError(f"missing file: {target}")
    return target


def skills(root):
    source = root / "tools/skills"
    for folder in sorted(source.iterdir()):
        if not folder.is_dir() or folder.name.startswith((".", "__")):
            continue
        path = require_file(source, folder.name + "/SKILL.md")
        header = path.read_text(encoding="utf-8").split("---\n", 2)
        if len(header) != 3 or header[0] or not header[2].strip():
            raise ValueError(f"{path}: missing frontmatter or body")
        # Project convention: flat, unquoted, single-line name and description.
        fields = {}
        for line in header[1].splitlines():
            key, separator, value = line.partition(": ")
            if not separator or key in fields or not value.strip():
                raise ValueError(f"{path}: bad field {key}")
            fields[key] = value.strip()
        if (not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder.name)
                or len(folder.name) > 64 or fields.get("name") != folder.name
                or not fields.get("description")):
            raise ValueError(f"{path}: invalid name or missing description")
        yield path, fields["description"]


def notes(root, config):
    scopes = {"shared", config["root"]["name"], *config["repositories"]}
    base = root / "knowledge"
    for path in sorted(base.rglob("*.md")):
        if path == base / "README.md":
            continue
        relative = path.relative_to(base)
        require_file(base, relative)
        lines = path.read_text(encoding="utf-8").splitlines()
        if (len(relative.parts) < 2 or relative.parts[0] not in scopes
                or not lines or not lines[0].startswith("# ") or not lines[0][2:].strip()
                or not re.search(r"\[[^]]+\]\([^)]+\)", "\n".join(lines[1:]))):
            raise ValueError(f"{path}: expected known scope, title and source link")
        yield path, lines[0][2:].strip(), relative.parts[0]


def check_links(root, config, selected):
    """Check relative Markdown links, deferring unloaded submodule paths."""
    required = ("README.md", "AGENTS.md", "docs/contracts.md", "docs/harness/README.md",
                "knowledge/README.md", "tools/skills/README.md", "CLAUDE.md")
    pages = {require_file(root, name) for name in required}
    for folder in ("knowledge", "tools/skills", "docs", "scenarios"):
        pages.update((root / folder).rglob("*.md"))
    for page in sorted(pages):
        for link in re.findall(r"\[[^]]*\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            raw = link.split("#", 1)[0]
            if not raw or raw.startswith(("https://", "http://", "mailto:")):
                continue
            target = (page.parent / raw).resolve()
            if Path(raw).is_absolute() or not target.is_relative_to(root):
                raise ValueError(f"{page}: link outside workspace: {link}")
            parts = target.relative_to(root).parts
            if parts and parts[0] in config["repositories"] and parts[0] not in selected:
                continue
            if not target.exists():
                raise ValueError(f"{page}: broken link: {link}")


def validate(root, config, selected=()):
    base = config["root"]
    for key in ("entry", "guide"):
        require_file(root, base[key])
    for name, spec in config["repositories"].items():
        if (not re.fullmatch(r"[A-Za-z0-9_-]+", name) or not spec["purpose"].strip()
                or not isinstance(spec["private"], bool)):
            raise ValueError(f"invalid repository: {name}")
        for key in ("entry", "guide"):
            relative = Path(spec[key])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError(f"{name}: invalid {key}")
            if name in selected:
                require_file(root / name, relative)
    for scenario, spec in config["scenarios"].items():
        if spec["application"] not in config["repositories"]:
            raise ValueError(f"{scenario}: unknown application")
        for filename in ("README.md", "graph.json", "spans.jsonl"):
            require_file(root, f"scenarios/{scenario}/{filename}")
    for client in (".agents", ".codex", ".claude"):
        alias = root / client / "skills"
        if not alias.is_symlink() or alias.readlink() != Path("../tools/skills"):
            raise ValueError(f"{alias}: expected relative link to ../tools/skills")
    procedures = list(skills(root))
    articles = list(notes(root, config))
    if not procedures or not articles:
        raise ValueError("empty skills or knowledge catalog")
    check_links(root, config, selected)
    index = (root / "tools/skills/README.md").read_text(encoding="utf-8")
    for path, _ in procedures:
        if f"]({path.parent.name}/SKILL.md)" not in index:
            raise ValueError(f"{path}: missing from skill index")
    return len(procedures), len(articles)


def route(root, config, target):
    entries = {config["root"]["name"]: config["root"], **config["repositories"]}
    if not target:
        here = Path.cwd().resolve()
        target = next((name for name in config["repositories"]
                       if here.is_relative_to(root / name)), config["root"]["name"])
    if target not in entries:
        raise ValueError("choose one of " + ", ".join(entries))
    spec = entries[target]
    base = root if target == config["root"]["name"] else root / target
    print(target, "·", spec["purpose"])
    if not (base / spec["guide"]).is_file():
        print("尚未初始化，请在主仓执行 python3 harness.py bootstrap"
              + (" --full（需要私仓权限）" if spec.get("private") else ""))
    print("工作区", root)
    print("先读", base / spec["guide"])
    print("实现", base / spec["entry"])
    print("协议", root / "docs/contracts.md")
    for path, title, scope in notes(root, config):
        if scope in ("shared", target):
            print("知识", title, path)
    for path, description in skills(root):
        print("Skill", path.parent.name, description, path)


def search(root, config, term):
    files = [path for path, _, _ in notes(root, config)]
    files.extend(path for path, _ in skills(root))
    files.extend([root / "docs/contracts.md", root / "docs/harness/README.md"])
    term = term.strip().casefold()
    if not term:
        raise ValueError("provide a keyword")
    hits = 0
    for path in files:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if term in line.casefold():
                print(f"{path.relative_to(root)}:{number} {line.strip()}")
                hits += 1
    if not hits:
        print("未找到匹配的知识或 Skill")
