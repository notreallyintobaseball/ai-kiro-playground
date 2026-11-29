class FooError(Exception):
    """this is my docstring"""

    def __init__(self) -> None:
        super().__init__("this is fooerror message")
