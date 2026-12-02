from collections.abc import Iterator
from contextlib import contextmanager

from fastmcp.exceptions import ToolError

from .inputs import load_ests


@contextmanager
def ests_errors() -> Iterator[None]:
    """
    Translation of the exceptions of esTS into tool errors

    Description:
        The message of EstsError and its subclasses says what is wrong with the
        input, so the model gets it as a tool error and not as a server failure.
        esTS is loaded on entry (load_ests)

    Raises:
        ToolError: If esTS raises EstsError
    """
    load_ests()
    from ests import EstsError

    try:
        yield
    except EstsError as error:
        raise ToolError(str(error)) from error
