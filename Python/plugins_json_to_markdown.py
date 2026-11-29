"""Convert an Unreal Engine plugin inventory JSON (available_plugins.json) to Markdown.

Usage:
    python plugins_json_to_markdown.py <input.json> [-o output.md]
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path


def anchor(text: str) -> str:
    return "".join(c for c in text.lower() if c.isalnum() or c in " -").strip().replace(" ", "-")


def status_tags(p: dict) -> str:
    tags = []
    if p.get("EnabledByDefault"):
        tags.append("Enabled by default")
    if p.get("IsBetaVersion"):
        tags.append("Beta")
    if p.get("IsExperimentalVersion"):
        tags.append("Experimental")
    if p.get("IsHidden"):
        tags.append("Hidden")
    return ", ".join(tags)


def render_plugin(p: dict) -> list[str]:
    name = p.get("Name") or "?"
    friendly = p.get("FriendlyName") or name
    title = friendly if friendly == name else f"{friendly} (`{name}`)"
    lines = [f"### {title}", ""]
    if p.get("Description"):
        lines += [str(p["Description"]).strip(), ""]

    meta = [
        ("Path", f"`{p['RelativePath']}`" if p.get("RelativePath") else None),
        ("Version", p.get("VersionName")),
        ("Created by", p.get("CreatedBy")),
        ("Status", status_tags(p) or None),
        ("Platforms", ", ".join(p.get("SupportedTargetPlatforms") or []) or None),
        ("Docs", p.get("DocsURL") or None),
    ]
    lines += [f"- **{k}:** {v}" for k, v in meta if v]

    modules = p.get("Modules") or []
    if modules:
        lines.append("- **Modules:** " + ", ".join(
            f"`{m.get('Name')}` ({m.get('Type')})" for m in modules
        ))
    deps = p.get("Dependencies") or []
    if deps:
        names = [d.get("Name") if isinstance(d, dict) else str(d) for d in deps]
        lines.append("- **Depends on:** " + ", ".join(f"`{n}`" for n in names))
    lines.append("")
    return lines


def render(data: dict) -> str:
    plugins = data.get("Plugins") or []
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for p in plugins:
        by_cat[(p.get("Category") or "").strip() or "Uncategorized"].append(p)
    cats = sorted(by_cat, key=str.casefold)

    out = [
        "# Available Unreal Engine Plugins",
        "",
        f"- **Generated:** {data.get('GeneratedAt')}",
        f"- **Engine plugins path:** `{data.get('EnginePluginsPath')}`",
        f"- **Total plugins:** {data.get('TotalPlugins', len(plugins))}",
        f"- **Enabled by default:** {data.get('EnabledByDefault')}",
        "",
        "## Categories",
        "",
    ]
    out += [f"- [{c}](#{anchor(c)}) ({len(by_cat[c])})" for c in cats]
    out.append("")

    for c in cats:
        out += [f"## {c}", ""]
        for p in sorted(by_cat[c], key=lambda x: (x.get("FriendlyName") or x.get("Name") or "").casefold()):
            out += render_plugin(p)
    return "\n".join(out).rstrip() + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path, help="Path to available_plugins.json")
    ap.add_argument("-o", "--output", type=Path, help="Output .md (default: alongside input)")
    args = ap.parse_args()

    # utf-8-sig tolerates the BOM PowerShell's ConvertTo-Json/Out-File often writes.
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    output = args.output or args.input.with_suffix(".md")
    output.write_text(render(data), encoding="utf-8", newline="\n")
    print(f"Wrote {len(data.get('Plugins') or [])} plugins to {output}")


if __name__ == "__main__":
    main()
