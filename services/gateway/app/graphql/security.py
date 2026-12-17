from typing import Any

from graphql.validation import NoSchemaIntrospectionCustomRule
from strawberry.extensions import AddValidationRules, MaxAliasesLimiter, QueryDepthLimiter


def security_extensions(app_env: str) -> list[Any]:
    ext: list[Any] = [QueryDepthLimiter(max_depth=8), MaxAliasesLimiter(max_alias_count=15)]
    if app_env == "prod":
        ext.append(AddValidationRules([NoSchemaIntrospectionCustomRule]))
    return ext