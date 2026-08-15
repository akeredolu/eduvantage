# apps/authentication/utils/device.py

import re


class DeviceParser:

    @staticmethod
    def browser(user_agent: str) -> str:
        if not user_agent:
            return "Unknown Browser"
        ua = str(user_agent).lower()
        if "edg" in ua:
            return "Edge"
        if "chrome" in ua and "edg" not in ua:
            return "Chrome"
        if "firefox" in ua:
            return "Firefox"
        if "safari" in ua and "chrome" not in ua:
            if "mobile" in ua or "iphone" in ua or "ipad" in ua:
                return "Mobile Safari"
            return "Safari"
        return "Unknown Browser"

    @staticmethod
    def browser_version(user_agent: str) -> str:
        if not user_agent:
            return ""
        ua_str = str(user_agent)

        # Chrome/140.0.0.0, Chrome 140, Firefox/120, etc.
        match = re.search(
            r"(?:Chrome|Firefox|Version|Edg|CriOS|Safari)[/\s](\d+)",
            ua_str,
            re.IGNORECASE,
        )
        if match:
            return match.group(1)

        match_fallback = re.search(r"[a-zA-Z]+[/\s](\d+)", ua_str)
        if match_fallback:
            return match_fallback.group(1)

        match_num = re.search(r"(\d+)", ua_str)
        return match_num.group(1) if match_num else ""

    @staticmethod
    def operating_system(user_agent: str) -> str:
        if not user_agent:
            return "Unknown OS"
        ua = str(user_agent).lower()
        if "iphone" in ua or "ipad" in ua:
            return "iOS"
        if "android" in ua:
            return "Android"
        if "windows" in ua:
            return "Windows"
        if "mac os" in ua or "macintosh" in ua or "mac os x" in ua:
            return "macOS"
        if "linux" in ua:
            return "Linux"
        return "Unknown OS"

    @staticmethod
    def device_name(user_agent: str) -> str:
        if not user_agent:
            return "Unknown Device"
        ua = str(user_agent).lower()

        if "iphone" in ua:
            return "iPhone"
        if "ipad" in ua:
            return "iPad"
        if "windows" in ua and "chrome" in ua:
            return "Chrome on Windows"
        if "macintosh" in ua or "mac os" in ua:
            return "Mac"
        if "windows" in ua:
            return "PC"
        if "android" in ua:
            return "Android Device"
        return "Unknown Device"

    @staticmethod
    def device_type(user_agent: str) -> str:
        if not user_agent:
            return "desktop"
        ua = str(user_agent).lower()
        if "mobile" in ua or "iphone" in ua or "android" in ua:
            return "mobile"
        if "ipad" in ua or "tablet" in ua:
            return "tablet"
        return "desktop"


def parse_user_agent(user_agent: str) -> dict:
    return {
        "browser": DeviceParser.browser(user_agent),
        "browser_version": DeviceParser.browser_version(user_agent),
        "operating_system": DeviceParser.operating_system(user_agent),
        "device_name": DeviceParser.device_name(user_agent),
        "device_type": DeviceParser.device_type(user_agent),
    }