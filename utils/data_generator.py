from faker import Faker

_fake = Faker()


class DataGenerator:
    @staticmethod
    def random_email() -> str:
        return _fake.email()

    @staticmethod
    def random_name() -> str:
        return _fake.name()

    @staticmethod
    def random_first_name() -> str:
        return _fake.first_name()

    @staticmethod
    def random_last_name() -> str:
        return _fake.last_name()

    @staticmethod
    def random_phone() -> str:
        return _fake.phone_number()

    @staticmethod
    def random_address() -> dict:
        return {
            "street": _fake.street_address(),
            "city": _fake.city(),
            "state": _fake.state(),
            "zip": _fake.zipcode(),
        }

    @staticmethod
    def random_password(length: int = 12) -> str:
        return _fake.password(length=length)

    @staticmethod
    def random_username() -> str:
        return _fake.user_name()
