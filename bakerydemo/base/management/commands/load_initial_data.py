import json
import os
import tempfile

from django.conf import settings
from django.core.files.storage import default_storage, FileSystemStorage
from django.core.management.base import BaseCommand
from django.core.management import call_command

from wagtail.models import Locale, Page, Site


class Command(BaseCommand):
    def _copy_files(self, local_storage, path):
        """
        Recursively copy files from local_storage to default_storage. Used
        to automatically bootstrap the media directory (both locally and on
        cloud providers) with the images linked from the initial data (and
        included in MEDIA_ROOT).
        """
        directories, file_names = local_storage.listdir(path)
        for directory in directories:
            self._copy_files(local_storage, path + directory + '/')
        for file_name in file_names:
            with local_storage.open(path + file_name) as file_:
                default_storage.save(path + file_name, file_)

    def handle(self, **options):
        fixtures_dir = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
        fixture_file = os.path.join(fixtures_dir, 'bakerydemo.json')

        print("Copying media files to configured storage...")
        local_storage = FileSystemStorage(os.path.join(fixtures_dir, 'media'))
        self._copy_files(local_storage, '')  # file storage paths are relative

        # Wagtail creates default Site and Page instances during install, but we already have
        # them in the data load. Remove the auto-generated ones.
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()

        # Translate the 2022 fixture without changing its source or primary keys.
        with open(fixture_file, encoding='utf-8') as source:
            records = json.load(source)
        locale = Locale.get_default()
        for record in records:
            if record['model'] == 'wagtailcore.page':
                record['fields'].setdefault('locale', locale.pk)
            if record['model'] in ('wagtailsearch.query', 'wagtailsearch.querydailyhits'):
                record['model'] = record['model'].replace('wagtailsearch.', 'wagtailsearchpromotions.')
            if record['model'] == 'wagtailcore.grouppagepermission':
                fields = record['fields']
                action = fields.pop('permission_type')
                if action == 'edit':
                    action = 'change'
                fields['permission'] = [action + '_page', 'wagtailcore', 'page']
        with tempfile.TemporaryDirectory() as directory:
            converted = os.path.join(directory, 'bakerydemo.json')
            with open(converted, 'w', encoding='utf-8') as target:
                json.dump(records, target)
            call_command('loaddata', converted, verbosity=0)
        call_command('update_index', verbosity=0)

        print("Awesome. Your data is loaded! The bakery's doors are almost ready to open...")
