from sqlalchemy.exc import IntegrityError


def get_integrity_error_details(
    exc: IntegrityError,
) -> tuple[str | None, str | None]:
    original_error = exc.orig

    sqlstate = None
    constraint = None

    while original_error is not None:
        sqlstate = (
            sqlstate
            or getattr(original_error, "sqlstate", None)
            or getattr(original_error, "pgcode", None)
        )

        constraint = constraint or getattr(
            original_error, "constraint_name", None
        )

        diag = getattr(original_error, "diag", None)

        if diag is not None:
            constraint = constraint or getattr(diag, "constraint_name", None)

        if sqlstate is not None and constraint is not None:
            break

        original_error = original_error.__cause__ or original_error.__context__

    return sqlstate, constraint
