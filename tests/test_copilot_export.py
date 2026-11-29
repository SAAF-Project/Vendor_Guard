import shutil
import subprocess
import sys

import pytest

from copilot_studio import build as copilot_build


def test_build_creates_package(tmp_path):
    written = copilot_build.build(tmp_path / "dist")
    names = {p.name for p in written}
    assert "agent_instructions.md" in names
    assert "document_validity_rules.md" in names
    assert "subcontracting_chain.md" in names
    for fw in ("iso27001_controls.md", "nis2_measures.md", "bio2_controls.md",
               "dora_requirements.md", "bio2_controls.md", "ai_act_requirements.md",
               "altai_requirements.md", "ec_ethics_guidelines.md"):
        assert fw in names


def test_pipeline_only_prompt_not_exported(tmp_path):
    written = copilot_build.build(tmp_path / "dist")
    assert "document_validity.md" not in {p.name for p in written}


def test_knowledge_matches_prompts_source(tmp_path):
    out = tmp_path / "dist"
    copilot_build.build(out)
    src = copilot_build.PROMPTS_DIR / "bio2_controls.md"
    assert (out / "knowledge" / "bio2_controls.md").read_text() == src.read_text()


def test_copilot_override_replaces_prompt(tmp_path):
    out = tmp_path / "dist"
    copilot_build.build(out)
    src = copilot_build.OVERRIDES_DIR / "dora_requirements.md"
    built = out / "knowledge" / "dora_requirements.md"
    assert built.read_text() == src.read_text()
    assert built.read_text() != (copilot_build.PROMPTS_DIR / "dora_requirements.md").read_text()


def test_every_override_matches_a_prompt_name():
    prompt_names = {p.name for p in copilot_build.PROMPTS_DIR.glob("*.md")}
    for p in copilot_build.OVERRIDES_DIR.glob("*.md"):
        assert p.name in prompt_names, f"{p.name} overrides nothing in prompts/"


def test_instructions_within_copilot_limit():
    text = (copilot_build.HERE / "agent_instructions.md").read_text(encoding="utf-8")
    assert len(text) <= copilot_build.INSTRUCTIONS_MAX_CHARS


def test_instructions_reference_every_knowledge_file(tmp_path):
    out = tmp_path / "dist"
    copilot_build.build(out)
    text = (out / "agent_instructions.md").read_text(encoding="utf-8")
    for f in (out / "knowledge").iterdir():
        assert f.stem in text, f"{f.name} not referenced in agent instructions"


def test_build_rejects_oversized_instructions(tmp_path, monkeypatch):
    monkeypatch.setattr(copilot_build, "INSTRUCTIONS_MAX_CHARS", 10)
    with pytest.raises(ValueError):
        copilot_build.build(tmp_path / "dist")


def test_build_does_not_delete_unrelated_files_in_out_dir(tmp_path):
    keep = tmp_path / "important.txt"
    keep.write_text("keep me")
    copilot_build.build(tmp_path)
    assert keep.read_text() == "keep me"


def test_rebuild_removes_stale_knowledge_files(tmp_path):
    copilot_build.build(tmp_path)
    stale = tmp_path / "knowledge" / "old_framework.md"
    stale.write_text("stale")
    copilot_build.build(tmp_path)
    assert not stale.exists()


@pytest.fixture
def copied_sources(tmp_path, monkeypatch):
    here = tmp_path / "copilot_studio"
    prompts = tmp_path / "prompts"
    shutil.copytree(copilot_build.HERE, here)
    shutil.copytree(copilot_build.PROMPTS_DIR, prompts)
    monkeypatch.setattr(copilot_build, "HERE", here)
    monkeypatch.setattr(copilot_build, "PROMPTS_DIR", prompts)
    monkeypatch.setattr(copilot_build, "OVERRIDES_DIR", here / "knowledge")
    return here, prompts


def snapshot(root):
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            files[path.relative_to(root)] = path.readlink()
        elif path.is_file():
            files[path.relative_to(root)] = path.read_bytes()
        else:
            files[path.relative_to(root)] = None
    return files


def test_cli_refuses_copilot_source_root_without_mutation(tmp_path, copied_sources):
    here, _ = copied_sources
    before = snapshot(tmp_path)
    command = subprocess.run(
        [sys.executable, str(here / "build.py"), "--out", "copilot_studio"],
        cwd=tmp_path, capture_output=True, text=True,
    )
    assert command.returncode != 0
    assert "overlaps build sources" in command.stderr
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize("directory", ["prompts", "prompts/new", "copilot_studio/knowledge/new"])
def test_source_directories_refused_before_creating_outputs(tmp_path, copied_sources, directory):
    before = snapshot(tmp_path)
    with pytest.raises(ValueError, match="overlaps build sources"):
        copilot_build.build(tmp_path / directory)
    assert snapshot(tmp_path) == before


def test_source_directory_symlink_alias_refused(tmp_path, copied_sources):
    here, _ = copied_sources
    alias = tmp_path / "alias"
    alias.symlink_to(here, target_is_directory=True)
    before = snapshot(tmp_path)
    with pytest.raises(ValueError, match="overlaps build sources"):
        copilot_build.build(alias)
    assert snapshot(tmp_path) == before


def test_case_alias_to_source_directory_refused_on_case_insensitive_filesystem(tmp_path, copied_sources):
    here, _ = copied_sources
    alias = here.with_name(here.name.upper())
    if not alias.exists():
        pytest.skip("Case-sensitive filesystem")
    before = snapshot(tmp_path)
    with pytest.raises(ValueError, match="overlaps build sources"):
        copilot_build.build(alias)
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize("target", ["knowledge", "instructions", "hardlink"])
def test_generated_targets_cannot_alias_source_paths(tmp_path, copied_sources, target):
    _, prompts = copied_sources
    out = tmp_path / "dist"
    out.mkdir()
    if target == "knowledge":
        (out / "knowledge").symlink_to(prompts, target_is_directory=True)
    else:
        (out / "knowledge").mkdir()
        (out / "knowledge" / "previous.md").write_text("previous export")
        instruction = out / "agent_instructions.md"
        if target == "instructions":
            instruction.symlink_to(prompts / "bio2_controls.md")
        else:
            instruction.hardlink_to(prompts / "bio2_controls.md")
    before = snapshot(tmp_path)
    with pytest.raises(ValueError):
        copilot_build.build(out)
    assert snapshot(tmp_path) == before


def test_generated_knowledge_cannot_contain_a_resolved_source_file(tmp_path, copied_sources):
    here, _ = copied_sources
    out = tmp_path / "dist"
    generated = out / "knowledge"
    generated.mkdir(parents=True)
    source = here / "knowledge" / "iso27001_controls.md"
    linked_source = generated / "override-source.md"
    source.rename(linked_source)
    source.symlink_to(linked_source)
    before = snapshot(tmp_path)
    with pytest.raises(ValueError, match="overlaps build sources"):
        copilot_build.build(out)
    assert snapshot(tmp_path) == before


def test_cleanup_preserves_a_symlink_hop_used_by_source_knowledge(tmp_path, copied_sources):
    here, _ = copied_sources
    out = tmp_path / "dist"
    generated = out / "knowledge"
    generated.mkdir(parents=True)
    source = here / "knowledge" / "iso27001_controls.md"
    actual_source = tmp_path / "override-source.md"
    source.rename(actual_source)
    hop = generated / "hop.md"
    hop.symlink_to(actual_source)
    source.symlink_to(hop)
    before = snapshot(tmp_path)
    with pytest.raises(ValueError, match="symlinks"):
        copilot_build.build(out)
    assert snapshot(tmp_path) == before


def test_external_symlinked_output_build_and_rebuild(tmp_path, copied_sources):
    here, _ = copied_sources
    out = tmp_path / "external"
    out.mkdir()
    alias = tmp_path / "package"
    alias.symlink_to(out, target_is_directory=True)
    written = copilot_build.build(alias)
    assert all(path.is_relative_to(alias) for path in written)
    (out / "knowledge" / "stale.md").write_text("previous export")
    copilot_build.build(alias)
    assert not (out / "knowledge" / "stale.md").exists()
    for source in (here / "knowledge").glob("*.md"):
        assert (out / "knowledge" / source.name).read_bytes() == source.read_bytes()


def test_instructions_cover_engagement_roles():
    text = (copilot_build.HERE / "agent_instructions.md").read_text(encoding="utf-8")
    for needle in ("Subcontractor", "Vendor of the client", "Client (self-assessment)",
                   "DRAFT for auditor review", "Subcontracting Chain"):
        assert needle in text
