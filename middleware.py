class Middleware:
    def __init__(self, app):
        self.app = app
        self.middlewares = []
    
    def use(self, middleware_class):
        self.middlewares.append(middleware_class)
        return self
    
    def __call__(self, environ, start_response):
        def wrapped_start_response(status, headers):
            return start_response(status, headers)
        
        app = self.app
        for mw in reversed(self.middlewares):
            app = mw(app)
        
        return app(environ, wrapped_start_response)

class AuthMiddleware:
    def __init__(self, app):
        self.app = app
    
    def __call__(self, environ, start_response):
        token = environ.get('HTTP_AUTHORIZATION', '')
        if not token:
            start_response('401 Unauthorized', [('Content-Type', 'text/plain')])
            return [b'Authorization required']
        return self.app(environ, start_response)

class CorsMiddleware:
    def __init__(self, app):
        self.app = app
    
    def __call__(self, environ, start_response):
        def wrapped_start_response(status, headers):
            headers.append(('Access-Control-Allow-Origin', '*'))
            headers.append(('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE'))
            return start_response(status, headers)
        
        if environ.get('REQUEST_METHOD') == 'OPTIONS':
            start_response('200 OK', [
                ('Access-Control-Allow-Origin', '*'),
                ('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE'),
                ('Access-Control-Allow-Headers', 'Content-Type, Authorization')
            ])
            return [b'']
        
        return self.app(environ, wrapped_start_response)

class LoggingMiddleware:
    def __init__(self, app):
        self.app = app
    
    def __call__(self, environ, start_response):
        print(f"{environ.get('REQUEST_METHOD')} {environ.get('PATH_INFO')}")
        return self.app(environ, start_response)
