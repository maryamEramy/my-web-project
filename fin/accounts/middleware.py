from rest_framework_simplejwt.authentication import JWTAuthentication


class JWTAuthMiddleware:
    """Middleware to authenticate Django request.user from access_token cookie using SimpleJWT.

    If an 'access_token' cookie is present, we set HTTP_AUTHORIZATION and try to authenticate
    using SimpleJWT's JWTAuthentication. If successful, request.user is replaced with the JWT user.
    This allows existing Django views and @login_required decorators to work with JWT stored in cookies.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.auth = JWTAuthentication()

    def __call__(self, request):
        access = request.COOKIES.get('access_token')
        if access:
            # Ensure request has an Authorization header for JWTAuthentication
            if 'HTTP_AUTHORIZATION' not in request.META:
                request.META['HTTP_AUTHORIZATION'] = f'Bearer {access}'
            try:
                user_auth_tuple = self.auth.authenticate(request)
                if user_auth_tuple is not None:
                    user, validated_token = user_auth_tuple
                    request.user = user
            except Exception:
                # Invalid token or authentication error — ignore and let Django handle anonymous user
                pass

        response = self.get_response(request)
        return response
