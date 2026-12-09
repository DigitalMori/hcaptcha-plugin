from typing import Any, Dict, List, Mapping, Optional

from app.core.captcha import ICaptchaProvider
from app.core.i18n import N_
from app.core.plugins import BasePlugin
from app.plugins.hcaptcha.provider import HcaptchaConfig, HcaptchaProvider


class HcaptchaPlugin(BasePlugin):
    """Protects login and registration with hCaptcha."""

    id = "hcaptcha"
    name = "hCaptcha"
    version = "1.0.0"
    description = "Protects login and registration forms with hCaptcha."
    author = "ZenShop Team"

    def get_extra_settings_schema(self) -> List[Dict[str, Any]]:
        return [
            {
                "key": "hcaptcha_site_key",
                "label": N_("hCaptcha Site Key"),
                "type": "text",
                "default": "",
                "description": N_("Public site key from the hCaptcha dashboard."),
            },
            {
                "key": "hcaptcha_secret_key",
                "label": N_("hCaptcha Secret Key"),
                "type": "password",
                "default": "",
                "description": N_("Account secret used by the server to verify responses. Stored encrypted."),
            },
            {
                "key": "hcaptcha_protect_login",
                "label": N_("Protect Login"),
                "type": "boolean",
                "default": True,
                "description": N_("Require hCaptcha on storefront and backoffice login."),
            },
            {
                "key": "hcaptcha_protect_register",
                "label": N_("Protect Registration"),
                "type": "boolean",
                "default": True,
                "description": N_("Require hCaptcha on customer registration."),
            },
        ]

    def get_captcha_provider(self, settings: Mapping[str, Any]) -> Optional[ICaptchaProvider]:
        config = HcaptchaConfig.from_settings(settings)
        return HcaptchaProvider(config) if config else None
