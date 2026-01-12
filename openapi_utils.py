import yaml

SPEC_PATH = "openapi.yaml"


def load_openapi_spec():
    with open(SPEC_PATH, "r") as f:
        return yaml.safe_load(f)


def get_allowed_query_params(path: str, method: str = "get"):
    """
    Extract allowed query parameter names from the OpenAPI spec
    for a given path and method.
    """
    spec = load_openapi_spec()

    params = spec["paths"][path][method]["parameters"]
    return {p["name"] for p in params}
