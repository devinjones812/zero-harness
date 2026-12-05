from zero_harness import config


def test_auto_review_needs_a_reviewer(monkeypatch):
    assert config.reviewer() is None
    assert config.get("mode") == "ask"
    monkeypatch.setenv("TYPESAFE_API_KEY", "x")
    assert config.reviewer() == "jev"
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    assert config.reviewer() == "openai"
    assert config.get("mode") == "auto-review"


def test_chosen_reviewer_needs_its_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "x")
    config.saved["approval_provider"] = "jev"
    assert config.reviewer() is None


def test_disabled_skills_are_not_listed(monkeypatch, tmp_path):
    from zero_harness import prompt

    for name in ["keep", "skip"]:
        (tmp_path / name).mkdir()
        (tmp_path / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {name} things\n---\n")
    monkeypatch.setattr(prompt, "SKILLS", tmp_path)
    config.saved["disabled_skills"] = ["skip"]
    listed = prompt.load_skills()
    assert "keep things" in listed
    assert "skip" not in listed


def test_skill_description_reads_yaml_blocks():
    from zero_harness.prompt import description

    assert description('name: a\ndescription: "One line."\n') == "One line."
    assert (
        description("description: >\n  First part,\n  second part.\nmetadata:\n  x: 1\n") == "First part, second part."
    )
