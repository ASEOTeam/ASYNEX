"""
Settings package initialization for ASYNEX.
Loads development or production settings based on DJANGO_SETTINGS_MODULE or ENVIRONMENT.
"""

import os

environment = os.getenv('DJANGO_ENVIRONMENT', 'development').lower()

if environment == 'production':
    from config.settings.production import *  # noqa: F401, F403
else:
    from config.settings.development import *  # noqa: F401, F403
