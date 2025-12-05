from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GovernmentFormViewSet, UserSubmissionViewSet

router = DefaultRouter()
router.register(r'forms', GovernmentFormViewSet)
router.register(r'submissions', UserSubmissionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
