"""Settings read from the environment (see .env.example)."""

import os
from dataclasses import dataclass

# Model server: an OpenAI-compatible endpoint on another machine in the LAN.
# The same URL is used from this host and from inside Docker containers,
# so the host must be an address both can reach (LAN IP, not localhost).
_HOST = os.environ.get("HL_LLM_HOST") or "192.168.0.8"
_PORT = os.environ.get("HL_LLM_PORT") or "8320"
_MAIN = os.environ.get("HL_MAIN_MODEL") or "qwen3.8-flash-next"


@dataclass(frozen=True)
class Settings:
    llm_host: str = _HOST
    llm_port: str = _PORT
    # HL_BASE_URL overrides host/port completely (e.g. https or a different path).
    base_url: str = os.environ.get("HL_BASE_URL") or f"http://{_HOST}:{_PORT}/v1"
    # Name of the env var holding the endpoint's API key (Pi reads it as $LOCAL_KEY).
    api_key_env: str = "LOCAL_KEY"
    main_model: str = _MAIN
    # Unset = "small" agents use the main model.
    small_model: str = os.environ.get("HL_SMALL_MODEL") or _MAIN
    pi_version: str = os.environ.get("HL_PI_VERSION", "0.85.1")

    def api_key(self) -> str:
        return os.environ.get(self.api_key_env, "dummy")


settings = Settings()


def shell_exports(s: Settings = settings) -> str:
    """Resolved settings as `export` lines, so shell scripts share these defaults."""
    import shlex

    values = {
        "HL_BASE_URL": s.base_url,
        "HL_MAIN_MODEL": s.main_model,
        "HL_SMALL_MODEL": s.small_model,
        s.api_key_env: s.api_key(),
    }
    return "\n".join(f"export {k}={shlex.quote(v)}" for k, v in values.items())


if __name__ == "__main__":
    # eval "$(uv run python -m harness_lab.core.config)"   (after loading .env)
    print(shell_exports())
