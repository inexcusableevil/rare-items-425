from django.db import migrations, models
from django.utils.text import slugify
from unidecode import unidecode


def populate_slugs(apps, schema_editor):
    item_model = apps.get_model("items", "Item")
    rows = item_model.objects.using(schema_editor.connection.alias)
    for item in rows.only("pk", "title").iterator():
        stem = slugify(unidecode(item.title))[:90].rstrip("-") or "item"
        rows.filter(pk=item.pk).update(slug=f"{stem}-{item.pk}")


class Migration(migrations.Migration):
    dependencies = [("items", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="item",
            name="slug",
            field=models.SlugField(
                "Адрес страницы", max_length=120, null=True
            ),
        ),
        migrations.RunPython(populate_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="item",
            name="slug",
            field=models.SlugField(
                "Адрес страницы", max_length=120, unique=True, blank=True
            ),
        ),
        migrations.AddField(
            model_name="item",
            name="is_budget",
            field=models.GeneratedField(
                expression=models.Case(
                    models.When(price__lte=5000, then=models.Value(True)),
                    default=models.Value(False),
                    output_field=models.BooleanField(),
                ),
                output_field=models.BooleanField(),
                db_persist=True,
                verbose_name="Цена до 5 000 ₽ включительно",
            ),
        ),
    ]
