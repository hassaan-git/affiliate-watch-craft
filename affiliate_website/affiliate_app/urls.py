from django.contrib.auth.views import LogoutView
from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    # Public
    path("", views.home, name="home"),
    path("watch/<int:pk>/", views.product_detail, name="product_detail"),
    path("category/<slug:category>/", views.category, name="category"),
    path("blog/", views.blog_list, name="blog_list"),
    path("blog/<slug:slug>/", views.blog_detail, name="blog_detail"),

    # Information pages (linked from the footer)
    path("about/", TemplateView.as_view(template_name="about.html"), name="about"),
    path("contact/", TemplateView.as_view(template_name="contact.html"), name="contact"),
    path("privacy-policy/", TemplateView.as_view(template_name="privacy.html"), name="privacy"),
    path(
        "affiliate-disclosure/",
        TemplateView.as_view(template_name="disclosure.html"),
        name="disclosure",
    ),

    # Owner-only management area
    path("manage/login/", views.OwnerLoginView.as_view(), name="manage_login"),
    path("manage/logout/", LogoutView.as_view(), name="manage_logout"),  # POST only
    path("manage/", views.dashboard, name="manage_dashboard"),
    path("manage/products/add/", views.product_create, name="product_create"),
    path("manage/products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("manage/products/<int:pk>/delete/", views.product_delete, name="product_delete"),

    path("manage/blog/", views.post_dashboard, name="manage_posts"),
    path("manage/blog/add/", views.post_create, name="post_create"),
    path("manage/blog/<int:pk>/edit/", views.post_edit, name="post_edit"),
    path("manage/blog/<int:pk>/delete/", views.post_delete, name="post_delete"),
]
