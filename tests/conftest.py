import pytest


def pytest_addoption(parser):
	parser.addoption("--live", action="store_true", default=False, help="Run live API tests requiring ANTHROPIC_API_KEY")


def pytest_configure(config):
	config.addinivalue_line("markers", "live: mark test as requiring a live ANTHROPIC_API_KEY")


def pytest_collection_modifyitems(config, items):
	if not config.getoption("--live"):
		skip_live = pytest.mark.skip(reason="pass --live to run live AI tests")
		for item in items:
			if "live" in item.keywords:
				item.add_marker(skip_live)
