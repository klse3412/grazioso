import json
import sys

from django.apps import AppConfig
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models.query_utils import DeferredAttribute


class SubmissionJSON(str):
    """Legacy JSON text that Wagtail can also unpack in get_data()."""

    def keys(self):
        return json.loads(self).keys()

    def __getitem__(self, key):
        if isinstance(key, str):
            return json.loads(self)[key]
        return super().__getitem__(key)


class SubmissionData(DeferredAttribute):
    """Keep JSON objects in storage and expose the original text interface."""

    def __get__(self, instance, owner=None):
        value = super().__get__(instance, owner)
        if isinstance(value, dict):
            return SubmissionJSON(json.dumps(value, cls=DjangoJSONEncoder))
        return value

    def __set__(self, instance, value):
        if isinstance(value, str):
            value = json.loads(value)
        instance.__dict__[self.field.attname] = value


def register_legacy_models():
    """Retain import paths for consumers of the 2022 models."""
    import wagtail
    from wagtail import models
    from wagtail.contrib.search_promotions.models import Query
    from wagtail.search import models as search_models

    sys.modules.setdefault('wagtail.core', wagtail)
    sys.modules.setdefault('wagtail.core.models', models)
    search_models.Query = Query


def register_submission_data():
    from wagtail.contrib.forms.models import FormSubmission

    field = FormSubmission._meta.get_field('form_data')
    if isinstance(FormSubmission.form_data, SubmissionData):
        return
    prepare = field.get_prep_value

    def prepare_json(value):
        # Avoid encoding the legacy text twice when saving a submission.
        if isinstance(value, SubmissionJSON):
            value = json.loads(value)
        return prepare(value)

    FormSubmission.form_data = SubmissionData(field)
    field.get_prep_value = prepare_json


class BaseConfig(AppConfig):
    name = 'bakerydemo.base'

    def ready(self):
        register_legacy_models()
        register_submission_data()
