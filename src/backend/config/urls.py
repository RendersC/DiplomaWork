from django.contrib import admin
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.views import AccountView, ConsentView, RegisterView
from analyses.views import AnalysisDetailView, AnalysisListView

admin.site.site_title = "CariesScan"
admin.site.index_title = "Administration"
admin.site.enable_nav_sidebar = False  # templates/admin/base_site.html has its own navigation

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/register", RegisterView.as_view()),
    path("api/auth/login", TokenObtainPairView.as_view()),
    path("api/auth/refresh", TokenRefreshView.as_view()),
    path("api/account", AccountView.as_view()),
    path("api/consent", ConsentView.as_view()),
    path("api/analyses", AnalysisListView.as_view()),
    path("api/analyses/<uuid:pk>", AnalysisDetailView.as_view()),
]
