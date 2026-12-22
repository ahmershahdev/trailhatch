from django.urls import path
from django.contrib.auth.views import LogoutView
from django.contrib import admin
from journeys import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", views.home, name="home"),
    path("explore/", views.explore, name="explore"),
    path("explore/<slug:slug>/", views.destination, name="destination"),
    path("explore/<slug:slug>/favorite/", views.favorite, name="favorite"),
    path("login/", views.auth_page, name="login"),
    path("register/", views.auth_page, {"register": True}, name="register"),
    path('verify/', views.verify_email, name='verify_email'),
    path('api/username-availability/', views.username_check, name='username_check'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('privacy-policy/', views.policy, {'kind': 'privacy'}, name='privacy'),
    path('terms-of-service/', views.policy, {'kind': 'terms'}, name='terms'),
    path('refund-policy/', views.policy, {'kind': 'refund'}, name='refund'),
    path('credits/', views.credits, name='credits'),
    path("logout/", LogoutView.as_view(), name="logout"),
    path('account/', views.account, name='account'),
    path("trips/", views.trips, name="trips"),
    path("trips/new/", views.create_trip, name="create_trip"),
    path("trips/<uuid:pk>/", views.trip_detail, name="trip"),
    path("trips/<uuid:pk>/edit/", views.mutate_trip, name="mutate_trip"),
    path("trips/<uuid:pk>/details/", views.edit_details, name="edit_details"),
    path("trips/<uuid:pk>/export/<str:format>/", views.export, name="export"),
    path("share/<uuid:token>/", views.shared, name="shared"),
    path("api/trips/", views.api_trips),
    path("api/trips/<uuid:pk>/", views.api_trip),
    path("robots.txt", views.seo_file, {"name": "robots.txt"}),
    path('favicon.ico', views.favicon),
    path("sitemap.xml", views.seo_file, {"name": "sitemap.xml"}),
    path("llms.txt", views.seo_file, {"name": "llms.txt"}),
    path("llms-full.txt", views.seo_file, {"name": "llms-full.txt"}),
]
handler404 = views.error404
handler403 = views.error403
handler500 = views.error500
