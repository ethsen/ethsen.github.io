#!/usr/bin/env python3
"""Regenerate assets/data/projects/index.json from the per-project JSON files.

The homepage cards read only index.json, so it must mirror each project's
summary fields. Run this after editing or adding a project:

    python3 scripts/build_index.py

Existing index order is preserved; new projects are appended alphabetically.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "assets" / "data" / "projects"
INDEX = DATA / "index.json"
FIELDS = ["slug", "title", "subtitle", "summary", "kicker", "year",
          "featured", "thumbnail", "tags", "mainTags", "tech"]


def main():
    projects = {}
    missing = []
    for path in sorted(DATA.glob("*.json")):
        if path == INDEX:
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        slug = data.get("slug")
        if slug != path.stem:
            raise SystemExit(f"{path.name}: slug {slug!r} does not match filename")
        projects[slug] = {k: data[k] for k in FIELDS if k in data}

        # Link hrefs are relative to /projects/project.html; make sure local
        # files (e.g. report PDFs) exist so no button points at a missing file.
        for link in data.get("links", []):
            href = link.get("href", "")
            if href.startswith(("http://", "https://", "mailto:")):
                continue
            target = (ROOT / "projects" / href).resolve()
            if not target.is_file():
                missing.append(f"{path.name}: {link.get('label')!r} -> {href}")

    if missing:
        raise SystemExit("Links to missing files (fix the href or remove the link):\n  "
                         + "\n  ".join(missing))

    order = []
    if INDEX.exists():
        existing = json.loads(INDEX.read_text(encoding="utf-8")).get("projects", [])
        order = [p["slug"] for p in existing if p.get("slug") in projects]
    order += [s for s in sorted(projects) if s not in order]

    out = {"projects": [projects[s] for s in order]}
    INDEX.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(order)} projects to {INDEX.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
