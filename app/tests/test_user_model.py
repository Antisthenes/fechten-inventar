from django.db import IntegrityError
import pytest

from items.models import User


@pytest.mark.django_db
def test_duplicate_email_raises_integrity_error():
    User.objects.create_user(
        username="a", email="dup@example.com", password="complex-pw-1234"
    )
    with pytest.raises(IntegrityError):
        User.objects.create_user(
            username="b", email="dup@example.com", password="complex-pw-1234"
        )
