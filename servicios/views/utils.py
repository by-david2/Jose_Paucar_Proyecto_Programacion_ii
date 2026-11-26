from django.core.paginator import Paginator

def paginar(request, queryset, por_pagina=10):
    page_obj = Paginator(queryset, por_pagina).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return {
        "page_obj": page_obj,
        "is_paginated": page_obj.has_other_pages(),
        "querystring": params.urlencode(),
    }
