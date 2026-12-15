from django.db import migrations


def preserve_legacy_data(apps, schema_editor):
    alias = schema_editor.connection.alias
    # Wagtail 6 retired the copy operation in searchpromotions.0004.
    # Keep the original keys for both daily hits and search promotions.
    for model in ('Query', 'QueryDailyHits'):
        old = apps.get_model('wagtailsearch', model)
        new = apps.get_model('wagtailsearchpromotions', model)
        rows = old.objects.using(alias).values().iterator()
        new.objects.using(alias).bulk_create(new(**row) for row in rows)

    # Wagtail creates permissions mid-migration (0086), before Django 6.1
    # renames them at post_migrate. Rename in place to preserve group grants.
    permission = apps.get_model('auth', 'Permission')
    revisions = permission.objects.using(alias).filter(
        content_type__app_label='wagtailcore', content_type__model='pagerevision',
    )
    for action in ('add', 'change', 'delete', 'view'):
        revisions.filter(codename=action + '_pagerevision').update(
            codename=action + '_revision', name='Can %s revision' % action,
        )


class Migration(migrations.Migration):
    dependencies = [
        ('base', '0007_alter_formfield_choices_and_more'),
        ('wagtailcore', '0066_collection_management_permissions'),
        ('wagtailsearch', '0006_customise_indexentry'),
        ('wagtailsearchpromotions', '0003_query_querydailyhits'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]
    run_before = [
        ('wagtailcore', '0070_rename_pagerevision_revision'),
        ('wagtailsearch', '0008_remove_query_and_querydailyhits_models'),
        ('wagtailsearchpromotions', '0005_switch_query_model'),
    ]
    operations = [migrations.RunPython(preserve_legacy_data)]
