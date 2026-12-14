from utils.data_generator import DataGenerator


def test_random_email_is_valid():
    email = DataGenerator.random_email()
    assert "@" in email
    assert "." in email


def test_random_name_is_string():
    name = DataGenerator.random_name()
    assert isinstance(name, str)
    assert len(name) > 0


def test_random_password_default_length():
    pwd = DataGenerator.random_password()
    assert len(pwd) >= 12


def test_random_password_custom_length():
    pwd = DataGenerator.random_password(length=20)
    assert len(pwd) == 20


def test_random_address_has_required_keys():
    addr = DataGenerator.random_address()
    assert "street" in addr
    assert "city" in addr
    assert "state" in addr
    assert "zip" in addr
