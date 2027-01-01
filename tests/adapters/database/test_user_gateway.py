import pytest


@pytest.mark.parametrize("user_type", ["real", "dummy"])
def test_user_selection(user_type) -> None: ...


@pytest.mark.parametrize("user_type", ["real", "dummy"])
def test_user_updating(user_type) -> None: ...


@pytest.mark.parametrize("user_type", ["real", "dummy"])
def test_user_insertion(user_type) -> None: ...


@pytest.mark.parametrize("user_type", ["real", "dummy"])
def test_bulk_user_updating(user_type) -> None: ...


@pytest.mark.parametrize("user_type", ["real", "dummy"])
def test_bulk_user_insertion(user_type) -> None: ...
