# ZenShop hCaptcha plugin

Protects the login and registration forms of [ZenShop](https://github.com/DigitalMori/ZenShop) with [hCaptcha](https://www.hcaptcha.com/).

## Settings

| Setting | Default | Meaning |
|---|---|---|
| hCaptcha Site Key | empty | Public key from the hCaptcha dashboard. |
| hCaptcha Secret Key | empty | Secret used by the server to verify responses. Stored encrypted. |
| Protect Login | on | Storefront and backoffice login. |
| Protect Registration | on | Customer registration. |

The plugin stays inactive until both keys are set.

## How it works

Each response is verified server-side with `siteverify`, bound to your site key, and the hostname it returns is checked. The plugin declares the hCaptcha origins it needs in the Content Security Policy.

## Install

Copy this repository to `app/plugins/hcaptcha` of a ZenShop checkout, then enable the plugin from the **Plugins** page and fill in its settings.

## Tests

The tests in `tests/` use ZenShop's fixtures: copy this repository to `app/plugins/hcaptcha` of a ZenShop checkout (a copy, not a symlink: the core refuses plugin folders outside `app/plugins`), then run from the ZenShop folder:

```bash
ENVIRONMENT=development python -m pytest -p tests.conftest <path to this repository>/tests
```

## License

GNU Affero General Public License v3.0 (see [LICENSE](LICENSE)), the same as ZenShop.
