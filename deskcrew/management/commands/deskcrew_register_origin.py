from django.core.management.base import BaseCommand, CommandError

from deskcrew.client import register_origin
from deskcrew.widget import config, widget_ready


class Command(BaseCommand):
    help = "Register DESKCREW['SITE_URL'] with DeskCrew so the widget is allowed on your domain"

    def handle(self, *args, **options):
        cfg = config()
        if not widget_ready(cfg) or not str(cfg.get("SITE_URL") or "").startswith("https://"):
            raise CommandError("DeskCrew: set DESKCREW['WIDGET_KEY'] (pub_...) and DESKCREW['SITE_URL'] (https://...) first")
        if register_origin():
            self.stdout.write(self.style.SUCCESS(f"DeskCrew: {cfg['SITE_URL']} registered"))
        else:
            raise CommandError("DeskCrew: registration failed; check the key on your dashboard's Install page")
