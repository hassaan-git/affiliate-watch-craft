from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.views import LoginView
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import OwnerLoginForm, PostForm, ProductForm
from .models import Post, Product


def is_owner(user):
    return user.is_authenticated and user.is_active and user.is_superuser


# Every management view uses this. Anyone who is not a logged-in superuser
# is sent to the login page.
owner_required = user_passes_test(is_owner, login_url="manage_login")


# ---------- Public ----------

def home(request):
    products = Product.objects.filter(is_active=True).prefetch_related("gallery")
    return render(request, "home.html", {"products": products})


def category(request, category):
    if category not in Product.Category.values:
        raise Http404("Unknown category")
    products = Product.objects.filter(is_active=True, category=category).prefetch_related("gallery")
    current = {"value": category, "label": Product.Category(category).label}
    return render(
        request, "home.html", {"products": products, "current_category": current}
    )


def product_detail(request, pk):
    products = Product.objects.prefetch_related("gallery")
    # Hidden products can only be previewed by the owner.
    if not is_owner(request.user):
        products = products.filter(is_active=True)
    product = get_object_or_404(products, pk=pk)

    related = Product.objects.none()
    if product.category:
        related = (
            Product.objects.filter(is_active=True, category=product.category)
            .exclude(pk=product.pk)
            .prefetch_related("gallery")[:3]
        )
    return render(request, "product_detail.html", {"product": product, "related": related})


def blog_list(request):
    posts = Post.objects.filter(is_published=True)
    return render(request, "blog_list.html", {"posts": posts})


def blog_detail(request, slug):
    # The owner can preview drafts; everyone else only sees published posts.
    posts = Post.objects.all() if is_owner(request.user) else Post.objects.filter(is_published=True)
    post = get_object_or_404(posts, slug=slug)
    return render(request, "blog_detail.html", {"post": post})


# ---------- Owner only ----------

class OwnerLoginView(LoginView):
    template_name = "manage/login.html"
    authentication_form = OwnerLoginForm
    next_page = "manage_dashboard"


@owner_required
def dashboard(request):
    products = Product.objects.all()
    return render(request, "manage/dashboard.html", {"products": products})


@owner_required
def product_create(request):
    form = ProductForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        product = form.save()
        messages.success(request, f"'{product.title}' was added.")
        return redirect("manage_dashboard")
    return render(request, "manage/product_form.html", {"form": form, "mode": "Add"})


@owner_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"'{product.title}' was updated.")
        return redirect("manage_dashboard")
    return render(
        request,
        "manage/product_form.html",
        {"form": form, "mode": "Edit", "product": product},
    )


@owner_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        title = product.title
        product.delete()
        messages.success(request, f"'{title}' was deleted.")
        return redirect("manage_dashboard")
    return render(request, "manage/product_confirm_delete.html", {"product": product})


# ----- Blog management -----

@owner_required
def post_dashboard(request):
    return render(request, "manage/posts.html", {"posts": Post.objects.all()})


@owner_required
def post_create(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        post = form.save()
        messages.success(request, f"'{post.title}' was saved.")
        return redirect("manage_posts")
    return render(request, "manage/post_form.html", {"form": form, "mode": "Write"})


@owner_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"'{post.title}' was updated.")
        return redirect("manage_posts")
    return render(
        request, "manage/post_form.html", {"form": form, "mode": "Edit", "post": post}
    )


@owner_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == "POST":
        title = post.title
        post.delete()
        messages.success(request, f"'{title}' was deleted.")
        return redirect("manage_posts")
    return render(request, "manage/post_confirm_delete.html", {"post": post})
