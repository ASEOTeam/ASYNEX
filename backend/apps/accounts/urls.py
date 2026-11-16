from django.urls import path
from apps.accounts.views import StudentActivationView, StudentProvisionView

app_name = "accounts"

urlpatterns = [
    path(
        "students/provision/",
        StudentProvisionView.as_view(),
        name="student-provision",
    ),
    path(
        "students/activate/",
        StudentActivationView.as_view(),
        name="student-activate",
    ),
]
