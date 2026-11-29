import json
import re
import argparse
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
INPUT_DIR = ROOT_DIR / "YouTubeTranscripts"
OUTPUT_DIR = ROOT_DIR / "markdowns"
SENTENCES_PER_PARAGRAPH = 5
MAX_OUTPUT_FILE_SIZE = 7 * 1024 * 1024  # 7 MiB


def to_paragraphs(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [
        " ".join(sentences[i:i + SENTENCES_PER_PARAGRAPH])
        for i in range(0, len(sentences), SENTENCES_PER_PARAGRAPH)
    ]


def render_markdown(data: dict) -> str:
    lines = [
        f"## {data['title']}",
        "",
        f"- **Channel:** {data.get('channel')}",
        f"- **URL:** {data.get('url')}",
        f"- **Length:** {data.get('length')}",
        "",
        "### Transcript",
        "",
    ]
    for paragraph in to_paragraphs(data.get("content", "")):
        lines.extend([paragraph, ""])
    return "\n".join(lines).rstrip() + "\n\n"


def safe_channel_name(data: dict, json_file: Path) -> str:
    channel_name = str(data.get("channel") or "").strip()
    if not channel_name:
        channel_name = "unknown_" + json_file.stem
    return re.sub(r"[^A-Za-z0-9._-]+", "_", channel_name).strip("._") or "unknown"


def safe_file_stem(data: dict, json_file: Path) -> str:
    title = str(data.get("title") or "").strip() or json_file.stem
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", title).strip("._")
    return safe or json_file.stem


def markdown_anchor(title: str) -> str:
    anchor = re.sub(r"[^\w -]", "", title.lower())
    return re.sub(r"\s+", "-", anchor.strip())


def write_individual(json_files: list[Path]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    used_names: set[str] = set()
    for json_file in json_files:
        data = json.loads(json_file.read_text(encoding="utf-8"))
        stem = safe_file_stem(data, json_file)
        candidate = stem
        suffix = 2
        while candidate.casefold() in used_names:
            candidate = f"{stem}_{suffix}"
            suffix += 1
        used_names.add(candidate.casefold())
        (OUTPUT_DIR / f"{candidate}.md").write_text(
            render_markdown(data), encoding="utf-8", newline=""
        )


def add_title_index(output_files: set[Path], json_files: list[Path]) -> None:
    """Add a title index to each combined file, linking to its transcript sections."""
    titles_by_channel: dict[str, list[str]] = {}
    for json_file in json_files:
        data = json.loads(json_file.read_text(encoding="utf-8"))
        titles_by_channel.setdefault(safe_channel_name(data, json_file), []).append(
            str(data.get("title") or json_file.stem)
        )

    for output_file in output_files:
        channel_name = output_file.stem.rsplit("_", 1)[0] if re.search(r"_\d+$", output_file.stem) else output_file.stem
        titles = titles_by_channel.get(channel_name, [])
        if not titles:
            continue
        index = "# Video Index\n\n" + "\n".join(
            f"- [{title}](#{markdown_anchor(title)})" for title in titles
        ) + "\n\n---\n\n"
        content = output_file.read_text(encoding="utf-8")
        output_file.write_text(index + content, encoding="utf-8", newline="")


def append_transcript(data: dict, json_file: Path, output_sizes: dict[str, int]) -> Path:
    # Keep this helper safe when called directly, outside main().
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    channel_name = safe_channel_name(data, json_file)
    section = render_markdown(data)
    section_size = len(section.encode("utf-8"))

    part = 1
    while True:
        suffix = f"_{part}" if part > 1 else ""
        output_file = OUTPUT_DIR / f"{channel_name}{suffix}.md"
        current_size = output_sizes.get(str(output_file))
        if current_size is None:
            current_size = output_file.stat().st_size if output_file.exists() else 0
        separator_size = 2 if current_size else 0
        if current_size + separator_size + section_size <= MAX_OUTPUT_FILE_SIZE:
            break
        part += 1

    # A single transcript can exceed the limit on its own. Keep it intact in a
    # new Markdown file instead of splitting or truncating its content.
    if current_size == 0 and section_size > MAX_OUTPUT_FILE_SIZE:
        output_file = OUTPUT_DIR / f"{channel_name}_{part}.md"

    with output_file.open("a", encoding="utf-8", newline="") as f:
        if current_size:
            f.write("\n")
        f.write(section)
    output_sizes[str(output_file)] = current_size + separator_size + section_size
    return output_file


def convert(json_file: Path, output_sizes: dict[str, int] | None = None) -> Path:
    data = json.loads(json_file.read_text(encoding="utf-8"))
    return append_transcript(data, json_file, output_sizes if output_sizes is not None else {})


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert YouTube transcript JSON files to Markdown.")
    parser.add_argument(
        "-individual", action="store_true",
        help="Write one Markdown file per video instead of combining by channel.",
    )
    args = parser.parse_args()
    OUTPUT_DIR.mkdir(exist_ok=True)
    json_files = sorted(INPUT_DIR.glob("*.json"))
    if args.individual:
        write_individual(json_files)
        print(f"Exported {len(json_files)} transcripts as individual Markdown files in {OUTPUT_DIR}")
        return

    output_sizes: dict[str, int] = {}
    output_files: set[Path] = set()
    for json_file in json_files:
        output_files.add(convert(json_file, output_sizes))
    add_title_index(output_files, json_files)
    print(f"Appended {len(json_files)} transcripts across channel Markdown files in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
