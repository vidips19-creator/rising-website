"""
WSGI entrypoint.

This module is also what Vercel builds (see ../vercel.json): the Python
runtime imports it and looks for a module-level `app`.
"""
import logging
import os

import django
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "risingcompute.settings")


def _collect_static_once() -> None:
    """
    Populate STATIC_ROOT on a serverless cold start.

    The deployment bundle is read-only, so `collectstatic` can't run at build
    time into the app directory the way it does on a VM -- on Vercel,
    STATIC_ROOT points at /tmp (see settings) and is filled here instead.

    Must run *before* get_wsgi_application(): WhiteNoise indexes STATIC_ROOT
    when the middleware is constructed, so anything written afterwards would
    be invisible to it until the next cold start.

    Only Django admin's CSS/JS depends on this; the API itself serves JSON, so
    a failure here must never take the API down.
    """
    from django.conf import settings

    if not settings.IS_SERVERLESS:
        return
    marker = settings.STATIC_ROOT / ".collected"
    if marker.exists():
        return
    try:
        from django.core.management import call_command

        settings.STATIC_ROOT.mkdir(parents=True, exist_ok=True)
        call_command("collectstatic", interactive=False, verbosity=0)
        marker.touch()
    except Exception:
        logging.getLogger(__name__).exception(
            "collectstatic failed; Django admin will render unstyled"
        )


django.setup()
_collect_static_once()

application = get_wsgi_application()

# Vercel's Python runtime resolves the WSGI callable by name (`app`), while
# gunicorn/nginx deploys use the conventional `application`. Both point at the
# same object.
app = application
