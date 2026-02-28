from .settings import *
import os
# Configuración de producción
DEBUG = False

ALLOWED_HOSTS = [
    'tuusername.pythonanywhere.com',  # Reemplaza con tu username
    'localhost',
    '127.0.0.1',
]

# Base de datos MySQL de PythonAnywhere
# =======================
# DATABASE
# =======================
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME', default='biblioteca_uni4'),
        'USER': config('DB_USER', default='root'),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}


# Archivos estáticos (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# Middleware para servir archivos estáticos
MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')

# Configuración de seguridad
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True

# CORS (ajustar según necesites)
CORS_ALLOWED_ORIGINS = [
    'https://tuusername.pythonanywhere.com',
]

# OAuth redirect URIs para producción
# Actualiza oauth_views.py para usar esta variable

OAUTH_REDIRECT_URI = 'https://tuusername.pythonanywhere.com/api/auth/google/callback/'