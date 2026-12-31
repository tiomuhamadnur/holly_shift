"""Server-side DataTables helpers for Django ListViews (RUI-T08, DEC-23).

The same URL renders HTML normally and DataTables JSON when ``datatables=1``.
Permissions and query filters stay in the existing view; no public endpoint is added.
"""
from __future__ import annotations

import re

from django.http import JsonResponse

_ROW_RE = re.compile(r"<tr\b[^>]*>.*?</tr>", re.DOTALL | re.IGNORECASE)
_TBODY_RE = re.compile(r"<tbody[^>]*>(.*?)</tbody>", re.DOTALL | re.IGNORECASE)


def _int_param(value, default: int, *, minimum: int = 0, maximum: int = 10000) -> int:
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return default
    return max(minimum, min(parsed, maximum))


def datatable_json_response(request, template_name: str, context: dict, records_total: int):
    """Render the normal table template and return its rows as DataTables JSON."""
    from django.template.loader import render_to_string

    html = render_to_string(template_name, context, request=request)
    tbody = _TBODY_RE.search(html)
    rows = _ROW_RE.findall(tbody.group(1)) if tbody else []
    page_obj = context.get("page_obj")
    filtered = page_obj.paginator.count if page_obj else len(context.get("object_list", []))
    if not filtered:
        rows = []
    return JsonResponse(
        {
            "draw": _int_param(request.GET.get("draw"), 1, minimum=1),
            "recordsTotal": records_total,
            "recordsFiltered": filtered,
            "data": rows,
        }
    )


class ServerSideDataTableMixin:
    """Add DataTables server-side processing to a Django ListView."""

    datatable_order_fields: tuple[str, ...] = ("code", "name")
    datatable_default_length = 25

    def get(self, request, *args, **kwargs):
        self._is_datatable = request.GET.get("datatables") == "1"
        self._datatable_length = self.datatable_default_length
        self._datatable_order = None
        if self._is_datatable:
            params = request.GET.copy()
            length = _int_param(params.get("length"), 25, minimum=1, maximum=100)
            start = _int_param(params.get("start"), 0, minimum=0)
            search = params.get("search[value]", "").strip()
            params["page"] = str(start // length + 1)
            if search:
                params["q"] = search
            request.GET = params
            self._datatable_length = length

            order_column = _int_param(params.get("order[0][column]"), -1, minimum=-1)
            if 0 <= order_column < len(self.datatable_order_fields):
                field = self.datatable_order_fields[order_column]
                if params.get("order[0][dir]") == "desc":
                    field = f"-{field}"
                self._datatable_order = field
        return super().get(request, *args, **kwargs)

    def get_paginate_by(self, queryset):
        if getattr(self, "_is_datatable", False):
            return self._datatable_length
        return super().get_paginate_by(queryset)

    def get_ordering(self):
        if getattr(self, "_datatable_order", None):
            return self._datatable_order
        return super().get_ordering()

    def render_to_response(self, context, **response_kwargs):
        if getattr(self, "_is_datatable", False):
            total = self.get_queryset().model._default_manager.count()
            return datatable_json_response(
                self.request,
                self.get_template_names()[0],
                context,
                total,
            )
        return super().render_to_response(context, **response_kwargs)
