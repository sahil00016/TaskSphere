import pytest

def test_pytest_setup():
    """Test that pytest is set up correctly."""
    assert True

def test_simple_addition():
    """Test a simple addition operation."""
    assert 1 + 1 == 2
    
def test_with_fixture(tmp_path):
    """Test with a pytest built-in fixture."""
    test_file = tmp_path / "test.txt"
    test_file.write_text("Hello, world!")
    assert test_file.read_text() == "Hello, world!"

@pytest.mark.parametrize("a,b,expected", [
    (1, 1, 2),
    (2, 3, 5),
    (5, 5, 10)
])
def test_parametrized(a, b, expected):
    """Test parametrized test function."""
    assert a + b == expected