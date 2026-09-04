import json
from unittest import mock

from django.http import HttpResponse, JsonResponse
from django.template import Context, Template
from django.test import SimpleTestCase, override_settings

from deskcrew.client import create_ticket, register_origin
from deskcrew.middleware import DeskcrewMiddleware
from deskcrew.widget import build_tag


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class WidgetTests(SimpleTestCase):
    def test_tag_has_key_board_and_defer(self):
        tag = build_tag()
        self.assertIn('src="https://deskcrew.io/desk.js"', tag)
        self.assertIn('data-key="pub_abc123"', tag)
        self.assertIn('data-board="acme"', tag)
        self.assertTrue(tag.endswith(" defer></script>"))

    @override_settings(DESKCREW={"WIDGET_KEY": "pub_bad key!"})
    def test_bad_key_gives_empty(self):
        self.assertEqual(build_tag(), "")

    @override_settings(DESKCREW={"WIDGET_KEY": "pub_abc123", "COLOR": "red", "BOARD": "Not Slug", "POSITION": "top"})
    def test_bad_optionals_are_dropped(self):
        tag = build_tag()
        self.assertNotIn("data-color", tag)
        self.assertNotIn("data-board", tag)
        self.assertNotIn("data-position", tag)

    @override_settings(DESKCREW={"WIDGET_KEY": "pub_abc123", "GREETING": '"><img src=x>'})
    def test_greeting_is_escaped(self):
        self.assertNotIn("<img", build_tag())

    def test_template_tag_renders(self):
        out = Template("{% load deskcrew %}{% deskcrew_widget %}").render(Context({}))
        self.assertIn("desk.js", out)


class MiddlewareTests(SimpleTestCase):
    def run_mw(self, response):
        return DeskcrewMiddleware(lambda r: response)(object())

    @override_settings(DESKCREW={"WIDGET_KEY": "pub_abc123", "AUTO_INJECT": True})
    def test_injects_before_body_on_html_200(self):
        res = self.run_mw(HttpResponse("<html><body><p>hi</p></body></html>"))
        body = res.content.decode()
        self.assertIn("desk.js", body)
        self.assertLess(body.index("desk.js"), body.index("</body>"))

    @override_settings(DESKCREW={"WIDGET_KEY": "pub_abc123", "AUTO_INJECT": True})
    def test_leaves_json_and_errors_alone(self):
        self.assertNotIn(b"desk.js", self.run_mw(JsonResponse({"a": 1})).content)
        self.assertNotIn(b"desk.js", self.run_mw(HttpResponse("<html><body></body></html>", status=500)).content)

    @override_settings(DESKCREW={"WIDGET_KEY": "pub_abc123", "AUTO_INJECT": True})
    def test_no_double_injection(self):
        once = self.run_mw(HttpResponse("<html><body></body></html>")).content.decode()
        twice = self.run_mw(HttpResponse(once)).content.decode()
        self.assertEqual(twice.count("desk.js"), 1)

    def test_off_by_default(self):
        self.assertNotIn(b"desk.js", self.run_mw(HttpResponse("<html><body></body></html>")).content)


class ClientTests(SimpleTestCase):
    def test_register_origin_posts_key_and_origin(self):
        seen = {}

        def opener(req, timeout=0):
            seen["url"] = req.full_url
            seen["body"] = json.loads(req.data.decode())
            return FakeResponse()

        self.assertTrue(register_origin(opener=opener))
        self.assertEqual(seen["url"], "https://deskcrew.io/api/widget/register-origin")
        self.assertEqual(seen["body"], {"key": "pub_abc123", "origin": "https://www.example.com"})

    def test_create_ticket_sets_origin_and_refuses_empty(self):
        seen = {}

        def opener(req, timeout=0):
            seen["origin"] = req.get_header("Origin")
            return FakeResponse()

        self.assertTrue(create_ticket("a@b.c", "help", name="Ada", opener=opener))
        self.assertEqual(seen["origin"], "https://www.example.com")
        self.assertFalse(create_ticket("", "help", opener=opener))

    def test_network_failure_is_false(self):
        def opener(req, timeout=0):
            raise OSError("down")

        self.assertFalse(create_ticket("a@b.c", "help", opener=opener))
