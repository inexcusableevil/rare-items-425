from django.db import migrations, models
from django.db.models.functions import Coalesce


def populate_query_keys(apps, schema_editor):
    model = apps.get_model("wanted", "SearchRequest")
    records = model.objects.using(schema_editor.connection.alias)
    for record in records.only("id", "query").iterator():
        records.filter(pk=record.pk).update(
            query_key=record.query.strip().casefold()
        )


class Migration(migrations.Migration):
    dependencies = [
        ("wanted", "0001_initial"),
        ("items", "0002_item_slug_and_is_budget"),
    ]

    operations = [
        migrations.AddField(
            model_name="searchrequest",
            name="query_key",
            field=models.CharField(default="", editable=False, max_length=600),
            preserve_default=False,
        ),
        migrations.RunPython(populate_query_keys, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="searchrequest",
            constraint=models.UniqueConstraint(
                "user", "query_key", Coalesce("category", 0),
                Coalesce("max_price", 0),
                condition=models.Q(status="active"),
                name="unique_active_search_request",
            ),
        ),
    ]
