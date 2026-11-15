from uuid import uuid4

from django.utils.text import slugify
from unidecode import unidecode


def make_item_slug(title, suffix=None):
    stem = slugify(unidecode(title))[:90].rstrip("-") or "item"
    suffix = suffix if suffix is not None else uuid4().hex[:12]
    return f"{stem}-{suffix}"
