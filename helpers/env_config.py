import os

_ENV_TARGETS = {
    "demo": {
        "datagouv_api": "https://staging.data.public.lu/api/",
        "site": "https://staging.data.public.lu/",
        "tabular_api": "https://tabular-api.staging.data.public.lu/api/",
        "metrics_api": "https://metric-api.data.public.lu/api/",  # No demo/staging for Metrics API
        "crawler_api": "https://demo-crawler.data.public.lu/api/",
    },
    "prod": {
        "datagouv_api": "https://data.public.lu/api/",
        "site": "https://data.public.lu/",
        "tabular_api": "https://tabular-api.data.public.lu/api/",
        "metrics_api": "https://metric-api.data.public.lu/api/",
        "crawler_api": "https://crawler.data.public.lu/api/",
    },
}


def get_base_url(api_name: str) -> str:
    """
    Get the base URL for a specific API in the current environment.

    Reads DATAGOUV_API_ENV environment variable (demo|prod). Defaults to prod if not set or invalid.

    Args:
        api_name: API name to get the endpoint for.
                  Valid values: "datagouv_api", "site", "tabular_api", "metrics_api", "crawler_api"

    Returns:
        The API endpoint URL as a string.

    Raises:
        KeyError: If api_name is not a valid API name.
    """
    env_name: str = os.getenv("DATAGOUV_API_ENV", "prod").strip().lower()
    if env_name not in _ENV_TARGETS:
        env_name = "prod"
    config: dict = _ENV_TARGETS[env_name]
    if api_name not in config:
        raise KeyError(
            f"Invalid api_name: {api_name}. "
            f"Valid values are: {', '.join(config.keys())}"
        )
    return config[api_name]
