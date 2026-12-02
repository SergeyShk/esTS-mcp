import pytest
from ests import BasicStats, SourceError
from fastmcp.exceptions import ToolError

from ests_mcp.errors import ests_errors


def test_ests_errors():
    with (
        pytest.raises(ToolError, match=r"^The data source has no words$") as info,
        ests_errors(),
    ):
        BasicStats("")
    assert isinstance(info.value.__cause__, SourceError)


def test_other_errors_pass():
    with pytest.raises(ZeroDivisionError), ests_errors():
        _ = 1 / 0
