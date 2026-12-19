import pytest
from pydantic import ValidationError

from user_backend.schemas.user import CreateUser, UpdateUser, UserInfo


def test_create_user_default_male() -> None:
    user = CreateUser(name="Максим", age=20)
    assert user.male is True


def test_update_user_partial_fields() -> None:
    patch = UpdateUser(age=25)
    assert patch.name is None
    assert patch.age == 25
    assert patch.male is None


def test_user_info_schema() -> None:
    info = UserInfo(id=1, name="Елена", age=19, male=False)
    assert info.model_dump() == {
        "id": 1,
        "name": "Елена",
        "age": 19,
        "male": False,
    }


def test_create_user_invalid_age_raises() -> None:
    with pytest.raises(ValidationError):
        CreateUser(name="Ошибка", age="invalid")  # type: ignore[arg-type]
