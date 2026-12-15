def upsert_rows(model, rows, *, unique_fields, update_fields):
    for row in rows:
        lookup = {}
        for field in unique_fields:
            row_field = field if field in row else f"{field}_id"
            lookup[row_field] = row[row_field]
        lookup_fields = set(lookup)
        create_defaults = {
            field: value for field, value in row.items() if field not in lookup_fields
        }
        defaults = {}
        for field in update_fields:
            row_field = field if field in row else f"{field}_id"
            if row_field in row:
                defaults[row_field] = row[row_field]
        model.objects.filter(is_deleted=False).update_or_create(
            **lookup,
            defaults=defaults,
            create_defaults=create_defaults,
        )
