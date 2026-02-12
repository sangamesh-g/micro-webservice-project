# DRF Filter, Search, Ordering, Pagination Notes

This is now enabled in both services:

- `auth_service/auth_service/settings/base.py`
- `sample_service/sample_service/settings.py`

## Enabled Global DRF Settings

```python
"DEFAULT_FILTER_BACKENDS": [
    "django_filters.rest_framework.DjangoFilterBackend",
    "rest_framework.filters.SearchFilter",
    "rest_framework.filters.OrderingFilter",
],
"DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
"PAGE_SIZE": 20  # via DRF_PAGE_SIZE env
```

## Dependencies / Apps

- Added package: `django-filter`
- Added app: `django_filters` in `INSTALLED_APPS`

## How It Works

Global defaults are enabled, but each list endpoint should define:

- `filterset_fields` for exact filtering
- `search_fields` for `?search=...`
- `ordering_fields` (and optional `ordering` default)

Without these view-level fields, global backends are active but may not produce useful filtering behavior.

## Implemented Endpoint Example

`auth_service/apps/users/views/session.py` -> `UserSessionsView`

- `filterset_fields = ['is_active', 'ip_address']`
- `search_fields = ['ip_address', 'refresh_token_jti']`
- `ordering_fields = ['created_at', 'last_activity', 'expires_at']`
- `ordering = ['-created_at']`

## Query Examples

### Filtering

- `GET /api/auth/sessions/?is_active=true`
- `GET /api/auth/sessions/?ip_address=127.0.0.1`

### Search

- `GET /api/auth/sessions/?search=127.0.0.1`

### Ordering

- `GET /api/auth/sessions/?ordering=created_at`
- `GET /api/auth/sessions/?ordering=-created_at`

### Pagination (PageNumberPagination)

- `GET /api/auth/sessions/?page=1`
- `GET /api/auth/sessions/?page=2`

Page size is controlled globally by `DRF_PAGE_SIZE` env var (default `20`).

## Optional Next Improvements

1. Add `page_size_query_param = "page_size"` with max limit in a custom pagination class.
2. Add field aliases in search/filter docs per endpoint using `@extend_schema(parameters=[...])`.
3. Add index coverage for frequently filtered fields in large tables.
