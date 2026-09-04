"""DeskCrew for Django: the support widget and a small ticket client.

Settings (settings.py):

    DESKCREW = {
        "WIDGET_KEY": os.environ.get("DESKCREW_WIDGET_KEY"),  # pub_... from Dashboard -> Install
        "BOARD": "your-board",                               # optional
        "SITE_URL": "https://www.example.com",               # this site's public origin
        # "COLOR": "#4f46e5", "POSITION": "right", "GREETING": "Hi! How can we help?",
        # "ENABLED": True, "AUTO_INJECT": False,
    }
"""

__version__ = "1.0.0"
default_app_config = "deskcrew.apps.DeskcrewConfig"
