from ests_mcp.groups import DEFAULT_GROUPS, GROUPS


def test_groups():
    assert DEFAULT_GROUPS == ("basic", "readability")
    assert set(DEFAULT_GROUPS) <= set(GROUPS)
