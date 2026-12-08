import os

import jinja2.exceptions
from flask import redirect, render_template, request, session, url_for

from server import APP

from .services.authentication import is_authorized, userdata
from .services.database import is_valid_database_id
from .util import web_error


def needs_authentication(route: str) -> bool:
    return not any(
        [
            route.startswith(url_for("navlogin")),
            route.startswith(url_for("navlogout")),
            route.startswith(url_for("get_organisations")),
            route.startswith("/static"),
            route.startswith("/info/"),
            route.startswith("/whoami"),
            route.startswith("/login-oidc"),
            route.startswith("/login-local"),
            route.startswith("/login-keycloak"),
        ]
    )


@APP.before_request
def request_logger():
    if "static" not in request.path:
        APP.logger.info("Request")


@APP.before_request
def auth_guard():
    if not needs_authentication(request.path):
        return None
    if not is_authorized():
        return redirect(url_for("navlogin"))
    return None


@APP.before_request
def validate_database_ids():
    """Reject requests whose database ids contain other than alphanumeric symbols."""
    for key, value in (request.view_args or {}).items():
        if (key == "id" or key.endswith("_id")) and not is_valid_database_id(value):
            return web_error(
                400, f"Invalid database id for '{key}'.", component="SERVER"
            )
    return None


@APP.route("/")
def navhome():
    return redirect(url_for("navindex"))


@APP.route("/start")
def navindex():
    return render_template("index.html")


@APP.route("/info/source")
def navsource():
    if os.getenv("SOURCE_LINK") is not None:
        return redirect(str(os.getenv("SOURCE_LINK")))
    return render_template("missing-link.html")


@APP.route("/info/impressum")
def navimpressum():
    if os.getenv("IMPRESSUM_LINK") is not None:
        return redirect(str(os.getenv("IMPRESSUM_LINK")))
    return render_template("missing-link.html")


@APP.route("/info/datenschutz")
def navdatenschutz():
    if os.getenv("DATENSCHUTZ_LINK") is not None:
        return redirect(str(os.getenv("DATENSCHUTZ_LINK")))
    return render_template("missing-link.html")


@APP.route("/info/a11y")
def navbarrierefreiheit():
    if os.getenv("BARRIEREFREIHEIT_LINK") is not None:
        return redirect(str(os.getenv("BARRIEREFREIHEIT_LINK")))
    return render_template("missing-link.html")


@APP.route("/info/tos")
def navtos():
    TOS_FILE = "terms-of-service.html"
    try:
        return render_template(TOS_FILE)
    except jinja2.exceptions.TemplateNotFound:
        APP.logger.error(
            "Terms of Service not found. Please add your terms as 'server/templates/terms-of-service.html'"
        )
        return render_template("terms-of-service-missing.html")


@APP.route("/info/consent")
def navconsent():
    CONSENT_FILES = {"de": "data-consent.de.html", "en": "data-consent.en.html"}
    messages = {}
    for locale, filename in CONSENT_FILES.items():
        try:
            with open(filename) as f:
                data = f.read()
            messages[locale] = data
        except FileNotFoundError:
            APP.logger.error(
                f"Consent text not found. Please add your terms for '{locale}' as '{filename}'"
            )
    if len(messages) == 0:
        messages["en"] = (
            "Data Protection Agreement not found.<br />Please ask your administrator."
        )

    return messages


@APP.route("/package")
def navpackage():
    return render_template("package.html")


@APP.route("/package/<id>")
def navpackageedit(id):
    return render_template("package-edit.html")


@APP.route("/archive")
def navarchive():
    return render_template("archive.html")


@APP.route("/review")
def navreview():
    if not userdata().reviewer:
        return redirect(url_for("navhome"))
    return render_template("review.html")


@APP.route("/login")
def navlogin():
    if is_authorized():
        return redirect(url_for("navhome"))
    return render_template("login.html")


@APP.route("/logout", methods=["POST"])
def navlogout():
    session.clear()
    return redirect("/login")
