from importlib.resources import files

import miyar


def test_package_version_is_declared():
    assert miyar.__version__ == "0.2.0"


def test_pep561_typing_marker_is_in_package():
    assert files("miyar").joinpath("py.typed").is_file()
