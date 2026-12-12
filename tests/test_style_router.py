from studio.style_router import PROFILES, select_reference_style


def test_catalog_contains_all_24_reference_profiles():
    assert len(PROFILES) == 24
    assert len({profile[0] for profile in PROFILES}) == 24


def test_mythology_topic_routes_to_folk_or_mythic_art_direction():
    result = select_reference_style("A folk mythology story about a temple")
    assert result["profile_id"] in {"STYLE-02", "STYLE-14"}
    assert result["renderer_style"] in {"cutout_puppet", "cel_epic"}


def test_history_topic_routes_to_paper_atlas():
    result = select_reference_style("A short history of the Mughal era")
    assert result["profile_id"] == "STYLE-23"
    assert result["renderer_style"] == "paper_atlas"


def test_story_plan_context_affects_style_selection():
    result = select_reference_style(
        "A short story",
        {"title": "The missing evidence", "hook": "A mystery in the night", "beats": ["secret clue"]},
    )
    assert result["profile_id"] in {"STYLE-12", "STYLE-20"}


def test_unknown_topic_has_stable_fallback_and_discloses_limits():
    result = select_reference_style("A story about something unusual")
    assert result["profile_id"] == "STYLE-12"
    assert "does not reproduce" in result["rendering_limit"]
