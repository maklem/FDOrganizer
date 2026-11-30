from flask import session

from server import APP
from server.services.authentication import UserData
from server.source_import import needs_plugin_authentication


@needs_plugin_authentication
def _protected(source):
    return "ok"


def _session_user(plugins):
    return UserData(
        username="alice",
        displayname="Alice",
        organisation_id="org-1",
        plugins=plugins,
    ).as_dict()


def test_plugin_auth_accepts_dict_session_user():
    with APP.test_request_context("/import/dummy"):
        session["user"] = _session_user({"dummy": "token"})
        assert _protected(source="dummy") == "ok"


def test_plugin_auth_rejects_missing_token():
    with APP.test_request_context("/import/dummy"):
        session["user"] = _session_user({})
        assert _protected(source="dummy").status_code == 401


def test_plugin_auth_requires_login():
    with APP.test_request_context("/import/dummy"):
        assert _protected(source="dummy").status_code == 401
