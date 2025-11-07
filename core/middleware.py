from django.http import HttpResponseForbidden


class AdminStaffRestrictionMiddleware:
    """
    Middleware que bloquea el acceso a /admin/ a usuarios no staff.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/admin/') and request.user.is_authenticated:
            if not request.user.is_staff:
                return HttpResponseForbidden("Acceso restringido. Solo usuarios staff.")
        return self.get_response(request)
