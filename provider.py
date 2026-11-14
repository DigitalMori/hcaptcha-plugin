"""hCaptcha provider: configuration, widget descriptor and server-side verification."""

from dataclasses import dataclass, field
from typing import Any, Mapping, Optional

from app.core.captcha import CaptchaProtection, CaptchaWidget, SiteVerifyClient, setting_text

HCAPTCHA_VERIFY_URL = "https://api.hcaptcha.com/siteverify"
HCAPTCHA_SCRIPT_URL = "https://js.hcaptcha.com/1/api.js"
_HCAPTCHA_ORIGINS = ("https://hcaptcha.com", "https://*.hcaptcha.com")
HCAPTCHA_CSP_SOURCES = {
    "script-src": _HCAPTCHA_ORIGINS,
    "frame-src": _HCAPTCHA_ORIGINS,
    "style-src": _HCAPTCHA_ORIGINS,
    "connect-src": _HCAPTCHA_ORIGINS,
}


@dataclass(frozen=True)
class HcaptchaConfig:
    site_key: str
    secret_key: str
    protection: CaptchaProtection = field(default_factory=CaptchaProtection)

    @classmethod
    def from_settings(cls, settings: Mapping[str, Any]) -> Optional["HcaptchaConfig"]:
        """``None`` until both keys are set (an unconfigured plugin never blocks logins)."""
        site_key = setting_text(settings, "hcaptcha_site_key")
        secret_key = setting_text(settings, "hcaptcha_secret_key")
        if not site_key or not secret_key:
            return None
        return cls(site_key=site_key, secret_key=secret_key, protection=CaptchaProtection.from_settings(settings, "hcaptcha"))


class HcaptchaProvider:
    provider_id = "hcaptcha"

    def __init__(self, config: HcaptchaConfig, client: Optional[SiteVerifyClient] = None):
        self._config = config
        self._client = client or SiteVerifyClient()

    def protects(self, action: str) -> bool:
        return self._config.protection.covers(action)

    def widget(self, action: str) -> CaptchaWidget:
        return CaptchaWidget(
            provider_id=self.provider_id,
            template="hcaptcha/templates/widget.jinja2",
            context={"hcaptcha_site_key": self._config.site_key, "hcaptcha_script_url": HCAPTCHA_SCRIPT_URL},
            csp_sources=HCAPTCHA_CSP_SOURCES,
        )

    def verify(self, token: str, action: str, remote_ip: Optional[str] = None) -> bool:
        # sitekey binds the token to this site's key, so tokens solved elsewhere are rejected.
        data = {"secret": self._config.secret_key, "response": token, "sitekey": self._config.site_key}
        if remote_ip:
            data["remoteip"] = remote_ip
        result = self._client.post(HCAPTCHA_VERIFY_URL, data)
        if result.get("success") is not True:
            return False
        from app.core.captcha import is_expected_captcha_hostname
        return is_expected_captcha_hostname(result.get("hostname"))
