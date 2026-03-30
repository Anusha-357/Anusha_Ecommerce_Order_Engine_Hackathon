def acquire_lock(queryset):
    """
    Acquire a row-level lock on the objects in the queryset.
    Should be used within a transaction.
    """
    return queryset.select_for_update()
