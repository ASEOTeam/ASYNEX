# flake8: noqa
"""
Development settings for ASYNEX.
Enables debug mode and relaxed CORS for local frontend/mobile dev.
"""

from config.settings.base import *

DEBUG = True

ALLOWED_HOSTS = ['*']

# Allow all origins in local development for React Vite & Flutter development
CORS_ALLOW_ALL_ORIGINS = True
