import ipaddress

from .models import ActivityLog


class ActivityLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if (
            request.method not in {"GET", "HEAD", "OPTIONS"}
            and response.status_code < 400
            and request.user.is_authenticated
        ):
            route_name = (
                request.resolver_match.view_name
                if request.resolver_match
                else request.path_info
            )
            action = f"{request.method} {route_name}"[:100]
            ip_address = request.META.get("REMOTE_ADDR")
            if ip_address:
                try:
                    ipaddress.ip_address(ip_address)
                except ValueError:
                    ip_address = None
            ActivityLog.objects.create(
                actor=request.user,
                action=action,
                description=f"{request.method} request to {route_name} returned HTTP {response.status_code}.",
                ip_address=ip_address or None,
                user_agent=request.META.get("HTTP_USER_AGENT", "")[:255],
            )
        return response
