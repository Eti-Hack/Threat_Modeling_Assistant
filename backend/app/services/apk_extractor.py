import re
import zipfile
from typing import List

from app.models.app_context import AppContext

_URL_RE = re.compile(r'https?://[^\s\'"<>\x00-\x1f]+')


def extract_apk(apk_path: str) -> AppContext:
    """Extract security metadata from an APK using androguard."""
    try:
        from androguard.misc import AnalyzeAPK
        a, _d, _dx = AnalyzeAPK(apk_path)

        return AppContext(
            package_name=a.get_package() or "",
            version=str(a.get_androidversion_name() or ""),
            permissions=_clean(list(a.get_permissions() or [])),
            exported_activities=_short(list(a.get_activities() or [])),
            exported_services=_short(list(a.get_services() or [])),
            exported_receivers=_short(list(a.get_receivers() or [])),
            exported_providers=_short(list(a.get_providers() or [])),
            endpoints=_extract_urls(apk_path),
        )
    except Exception:
        # Invalid APK or androguard unavailable: return empty context
        return AppContext()


def _short(items: list[str]) -> list[str]:
    return [x.split(".")[-1] for x in items]


def _clean(items: list[str]) -> list[str]:
    """Keep only the last segment of the permission name (e.g. CAMERA)."""
    return list({x.split(".")[-1] for x in items})


def _extract_urls(apk_path: str) -> list[str]:
    """Extract URLs from the APK text content."""
    urls: set[str] = set()
    try:
        with zipfile.ZipFile(apk_path, "r") as zf:
            for name in zf.namelist():
                if not (name.endswith(".xml") or name.startswith("assets/")):
                    continue
                try:
                    content = zf.read(name).decode("utf-8", errors="ignore")
                    urls.update(_URL_RE.findall(content)[:5])
                    if len(urls) >= 20:
                        break
                except Exception:
                    pass
    except Exception:
        pass
    return list(urls)[:20]
