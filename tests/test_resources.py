from gradpath import skills
from gradpath.resources import RESOURCES


def test_resources_use_known_skills_and_secure_links():
    assert set(RESOURCES) <= set(skills.all_skills())
    for link, goal in RESOURCES.values():
        assert goal and (link is None or link.startswith("https://"))
