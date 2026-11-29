"""Build the Copilot Studio package from the repo's single source of truth.

Framework knowledge is copied from prompts/ so the Python agents and the
Copilot Studio agent never drift apart.

Usage: python copilot_studio/build.py [--out copilot_studio/dist]
"""
import argparse
import shutil
from pathlib import Path

HERE = Path(__file__).parent
PROMPTS_DIR = HERE.parent / "prompts"
OVERRIDES_DIR = HERE / "knowledge"

# prompts/ files that are Python-pipeline internals, not framework knowledge
EXCLUDED_PROMPTS = {"document_validity.md"}

# Knowledge files that live in copilot_studio/ because only the Copilot agent uses them
COPILOT_ONLY_KNOWLEDGE = ["document_validity_rules.md", "subcontracting_chain.md"]

# Copilot Studio limit for agent instructions (characters)
INSTRUCTIONS_MAX_CHARS = 8000


def _is_within(path: Path, root: Path) -> bool:
    if path.is_relative_to(root):
        return True
    # resolve() follows symlinks but may retain case aliases on some filesystems.
    return root.exists() and any(
        ancestor.exists() and ancestor.samefile(root) for ancestor in (path, *path.parents)
    )


def _validate_destinations(out_dir: Path, knowledge_dir: Path, instructions_file: Path,
                           input_files: list[Path]) -> None:
    output = out_dir.resolve()
    source_root = HERE.resolve()
    input_dirs = (PROMPTS_DIR.resolve(), OVERRIDES_DIR.resolve())
    inputs = (*input_dirs, *(path.resolve() for path in input_files))
    destinations = (knowledge_dir.resolve(), instructions_file.resolve())
    if ((output.exists() and output.samefile(source_root))
            or any(_is_within(output, source) for source in input_dirs)
            or any(_is_within(dest, source) or _is_within(source, dest)
                   for dest in destinations for source in inputs)):
        raise ValueError(f"Output directory overlaps build sources: {out_dir}")
    # An input can depend on a symlink inside the cleanup tree even when its
    # final resolved target lies outside the tree.
    if knowledge_dir.is_symlink() or instructions_file.is_symlink() or any(
        path.is_symlink() for path in knowledge_dir.rglob("*")
    ):
        raise ValueError("Generated knowledge and instructions must be free of symlinks.")
    if instructions_file.exists() and (
        not instructions_file.is_file() or instructions_file.stat().st_nlink > 1
    ):
        raise ValueError("Generated instructions must be an unshared regular file.")


def build(out_dir: Path) -> list[Path]:
    instructions_source = HERE / "agent_instructions.md"
    instructions = instructions_source.read_text(encoding="utf-8")
    if len(instructions) > INSTRUCTIONS_MAX_CHARS:
        raise ValueError(
            f"agent_instructions.md is {len(instructions)} chars; "
            f"Copilot Studio allows {INSTRUCTIONS_MAX_CHARS}."
        )

    knowledge_dir = out_dir / "knowledge"
    instructions_file = out_dir / instructions_source.name
    prompt_files = sorted(PROMPTS_DIR.glob("*.md"))
    override_files = sorted(OVERRIDES_DIR.glob("*.md"))
    copilot_only = [HERE / name for name in COPILOT_ONLY_KNOWLEDGE]
    _validate_destinations(out_dir, knowledge_dir, instructions_file,
                           [instructions_source, *prompt_files, *override_files, *copilot_only])

    # Only clean what this script generates; never delete the whole out_dir,
    # which may be a directory the user pointed --out at.
    if knowledge_dir.exists():
        shutil.rmtree(knowledge_dir)
    knowledge_dir.mkdir(parents=True)

    written = [instructions_file]
    instructions_file.write_text(instructions, encoding="utf-8")

    # A file in copilot_studio/knowledge/ overrides the same-named file in prompts/.
    # This lets the Copilot edition use fuller framework text without changing the
    # shorter prompts the Python agents embed in their system prompts.
    sources = {p.name: p for p in prompt_files if p.name not in EXCLUDED_PROMPTS}
    sources.update({p.name: p for p in override_files})
    for name, src in sorted(sources.items()):
        dest = knowledge_dir / name
        shutil.copyfile(src, dest)
        written.append(dest)

    # Copilot-only knowledge files (not used by the Python pipeline)
    for src in copilot_only:
        dest = knowledge_dir / src.name
        shutil.copyfile(src, dest)
        written.append(dest)
    return written


def main():
    parser = argparse.ArgumentParser(description="Build the Copilot Studio package")
    parser.add_argument("--out", type=Path, default=HERE / "dist")
    args = parser.parse_args()
    for path in build(args.out):
        print(path)


if __name__ == "__main__":
    main()
