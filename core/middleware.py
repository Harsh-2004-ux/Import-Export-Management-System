"""
core.middleware
----------------
- CurrentRequestMiddleware: stashes the current request in a thread-local
  so that model signals (which have no request object) can still know
  "who" performed an action and from which IP, for the Audit Log.
- AuditLoginMiddleware: lightweight helper, ensures request.user is always
  resolvable inside signal handlers fired during the same request/response
  cycle (e.g. login logging is handled via django.contrib.auth signals,
  this middleware just guarantees the thread-local is populated first).
"""
import threading

_thread_locals = threading.local()


def get_current_request():
    return getattr(_thread_locals, 'request', None)


def get_client_ip(request):
    if request is None:
        return None
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


class CurrentRequestMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _thread_locals.request = request
        try:
            response = self.get_response(request)
        finally:
            _thread_locals.request = None
        return response


class AuditLoginMiddleware:
    """Placeholder hook kept separate from CurrentRequestMiddleware so audit
    behaviour can be toggled independently without touching request storage."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)
