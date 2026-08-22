class ApiTrailingSlashMiddleware:
    """Accept /api/... without a trailing slash so Next.js 308s do not break POST login."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path_info
        if path.startswith("/api/") and not path.endswith("/"):
            request.path_info = f"{path}/"
        return self.get_response(request)
