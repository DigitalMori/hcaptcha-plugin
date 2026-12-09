"""hCaptcha plugin: configuration gate and siteverify bound to the site key.

Run from a ZenShop checkout (it needs ZenShop's conftest and database fixtures):
install the plugin as app/plugins/hcaptcha, copy this file into ZenShop/tests/ and run pytest.
"""

from typing import Any, Dict, Optional

import httpx

from app.core.captcha import CaptchaAction, SiteVerifyClient
from app.core.security import is_sensitive_key
from app.plugins.hcaptcha.plugin import HcaptchaPlugin
from app.plugins.hcaptcha.provider import HCAPTCHA_VERIFY_URL, HcaptchaConfig, HcaptchaProvider


def _siteverify_client(body: Dict[str, Any], seen: Optional[list] = None, status: int = 200) -> SiteVerifyClient:
    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append((str(request.url), dict(httpx.QueryParams(request.content.decode()))))
        return httpx.Response(status, json=body)

    return SiteVerifyClient(transport=httpx.MockTransport(handler))


def test_plugin_stays_inactive_until_configured():
    plugin = HcaptchaPlugin()
    required = {'hcaptcha_site_key': 'site', 'hcaptcha_secret_key': 'secret'}
    assert plugin.get_captcha_provider({}) is None
    for missing in required:
        assert plugin.get_captcha_provider({k: v for k, v in required.items() if k != missing}) is None
    provider = plugin.get_captcha_provider(required)
    assert provider is not None and provider.protects(CaptchaAction.LOGIN) and provider.protects(CaptchaAction.REGISTER)


def test_secret_settings_are_encrypted_at_rest():
    assert any(is_sensitive_key(f["key"]) for f in HcaptchaPlugin().get_extra_settings_schema())


def test_hcaptcha_binds_token_to_site_key():
    seen: list = []
    provider = HcaptchaProvider(HcaptchaConfig(site_key="site", secret_key="secret"), _siteverify_client({"success": True}, seen))
    assert provider.verify("tok", "register") is True
    url, form = seen[0]
    assert url == HCAPTCHA_VERIFY_URL and form["sitekey"] == "site" and form["secret"] == "secret"


def test_hcaptcha_rejects_unsuccessful_response():
    provider = HcaptchaProvider(HcaptchaConfig(site_key="s", secret_key="k"), _siteverify_client({"success": False}))
    assert provider.verify("tok", "login") is False


def test_secret_setting_is_a_password_field_the_core_encrypts():
    from app.core.security import is_sensitive_key
    from app.plugins.hcaptcha.plugin import HcaptchaPlugin

    field = next(item for item in HcaptchaPlugin().get_extra_settings_schema() if item["key"] == "hcaptcha_secret_key")
    assert field["type"] == "password" and is_sensitive_key("hcaptcha_secret_key")
