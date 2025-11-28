# profiles/validators.py
import datetime
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_age_limit(date_of_birth):
    today = datetime.date.today()
    eighteen_years_ago = today - datetime.timedelta(days=18 * 365.25)

    if date_of_birth > eighteen_years_ago:
        raise ValidationError(
            _('Вы должны быть старше 18 лет для регистрации.'),
            code='invalid_age'
        )

