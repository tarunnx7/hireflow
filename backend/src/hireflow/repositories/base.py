from typing import Any

from sqlalchemy import Select


def apply_organization_scope(
    statement: Select[Any],
    model: type[Any],
    organization_id: Any,
) -> Select[Any]:
    if not hasattr(model, "organization_id"):
        raise TypeError(f"{model.__name__} does not support organization scoping.")

    return statement.where(model.organization_id == organization_id)
