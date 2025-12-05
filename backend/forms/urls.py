from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GovernmentFormViewSet, UserSubmissionViewSet, AnalyzeDocumentView, GenerateFilledPDFView

router = DefaultRouter()
router.register(r'forms', GovernmentFormViewSet)
router.register(r'submissions', UserSubmissionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('analyze-document/', AnalyzeDocumentView.as_view(), name='analyze-document'),
    path('generate-pdf/', GenerateFilledPDFView.as_view(), name='generate-pdf'),
]
