"""
URL configuration for ASYNEX project.
Modular routing with API versioning (v1).
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Version 1 API endpoints
    path('api/v1/', include('apps.core.urls')),
    path('api/v1/auth/', include('apps.accounts.auth_urls')),
    path('api/v1/accounts/', include('apps.accounts.urls')),
    path('api/v1/organization/', include('apps.organization.urls')),
    path('api/v1/access-control/', include('apps.access_control.urls')),
    path('api/v1/academics/', include('apps.academics.urls')),
    path('api/v1/timetable/', include('apps.timetable.admin_urls')),
    path('api/v1/teacher/', include('apps.academics.teacher_urls')),
    path('api/v1/teacher/', include('apps.timetable.teacher_urls')),
    path('api/v1/me/', include('apps.timetable.urls')),
    path('api/v1/me/', include('apps.attendance.me_urls')),
    path('api/v1/me/', include('apps.grading.me_urls')),
    path('api/v1/me/', include('apps.announcements.me_urls')),
    path('api/v1/me/', include('apps.notifications.me_urls')),
    path('api/v1/attendance/', include('apps.attendance.urls')),
    path('api/v1/grading/', include('apps.grading.urls')),
    path('api/v1/announcements/', include('apps.announcements.urls')),
]
