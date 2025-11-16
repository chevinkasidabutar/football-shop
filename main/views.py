from django.shortcuts import render, redirect, get_object_or_404
from django.http import (
    HttpResponse,
    HttpResponseRedirect,
    JsonResponse,
    HttpResponseBadRequest,
    HttpResponseForbidden,
)
from django.core import serializers
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.html import strip_tags
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
import json
from django.utils.html import strip_tags
import datetime
import requests
from .models import Product
from .forms import ProductForm
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.utils.html import strip_tags


@login_required(login_url='/login/')
def show_main(request):
    q = request.GET.get("q", "").strip()
    filter_type = request.GET.get("filter", "all")
    selected_category = request.GET.get("category", "")
    is_home = not (q or selected_category or filter_type == "my")

    qs = Product.objects.select_related("user").order_by("-created_at")

    if filter_type == "my":
        qs = qs.filter(user=request.user)

    if selected_category:
        qs = qs.filter(category=selected_category)

    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))

    product_list = list(qs)
    for p in product_list:
        p.can_edit = (p.user_id == request.user.id)
        if p.can_edit:
            p.edit_form = ProductForm(instance=p)

    popular_list = list(
        Product.objects.select_related("user").order_by("-views", "-created_at")[:2]
    )
    categories = list(
        Product.objects.order_by().values_list("category", flat=True).distinct()
    )

    context = {
        "is_home": is_home,
        "query": q,
        "filter_type": filter_type,
        "selected_category": selected_category,
        "categories": categories,
        "popular_list": popular_list,
        "product_list": product_list,
        "last_login": request.COOKIES.get("last_login", "Never"),
        "fixed_name": "Chevinka Queen Cilia Sidabutar",
        "npm": "2406437376",
        "kelas": "PBP F",
    }
    return render(request, "main.html", context)


def logout_user(request):
    logout(request)
    messages.success(request, "You have logged out successfully.")
    resp = redirect("main:login_user")
    resp.delete_cookie("last_login")
    return resp


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created! You can now log in.")
            return redirect("main:login_user")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserCreationForm()
    return render(request, "register.html", {"form": form})


def login_user(request):
    if request.method == "POST":
        # Pass `request` into AuthenticationForm so it can access request-specific
        # data (e.g. session, remote IP) and properly validate CSRF and other checks.
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            response = HttpResponseRedirect(reverse("main:show_main"))
            # simpan last_login di cookie (mirip football_news)
            response.set_cookie("last_login", str(datetime.datetime.now()))
            return response
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm(request)
    return render(request, "login.html", {"form": form})


@login_required(login_url='main:login_user')
def create_product(request):
    form = ProductForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        product_entry = form.save(commit=False)
        product_entry.user = request.user
        product_entry.save()
        return redirect("main:show_main")
    return render(request, "create_products.html", {"form": form})


@login_required(login_url='main:login_user')
def edit_product(request, id):
    product = get_object_or_404(Product, pk=id, user=request.user)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect("main:show_main")
    else:
        form = ProductForm(instance=product)
    return render(request, "edit_product.html", {"form": form, "product": product})


@login_required(login_url='main:login_user')
def delete_product(request, id):
    product = get_object_or_404(Product, pk=id)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Produk berhasil dihapus.")
        return redirect("main:show_main")
    return render(request, "confirm_delete.html", {"product": product})


@login_required(login_url='main:login_user')
def show_product(request, id):
    product = get_object_or_404(Product, pk=id)
    if hasattr(product, "increment_views"):
        product.increment_views()
    return render(request, "products_detail.html", {"product": product})


def show_products_json(request):
    q = (request.GET.get("q") or "").strip()
    filter_type = (request.GET.get("filter") or "all").strip()
    category = (request.GET.get("category") or "").strip()

    qs = Product.objects.select_related("user").order_by("-created_at")

    if filter_type == "my":
        if request.user.is_authenticated:
            qs = qs.filter(user=request.user)
        else:
            qs = qs.none()

    if category:
        qs = qs.filter(category=category)

    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))

    data = []
    for p in qs:
        data.append(
            {
                "id": p.id,
                "name": p.name,
                "price": p.price,
                "description": p.description,
                "thumbnail": p.thumbnail,
                "category": p.category,
                "is_featured": p.is_featured,
                "stock": p.stock,
                "sold_count": p.sold_count,
                "size": p.size,
                "color": p.color,
                "created_at": p.created_at.isoformat() if p.created_at else None,
                "user_id": p.user_id,
                "user_username": p.user.username if p.user else None,
                "views": p.views,
            }
        )
    return JsonResponse(data, safe=False)


def show_product_json_by_id(request, product_id):
    try:
        p = Product.objects.get(pk=product_id)
    except Product.DoesNotExist:
        return JsonResponse({"detail": "Not found"}, status=404)

    data = {
        "id": p.id,
        "name": p.name,
        "price": p.price,
        "description": p.description,
        "thumbnail": p.thumbnail,
        "category": p.category,
        "is_featured": p.is_featured,
        "stock": p.stock,
        "sold_count": p.sold_count,
        "created_at": p.created_at.isoformat() if p.created_at else None,
        "user_id": p.user_id,
        "user_username": p.user.username if p.user else None,
        "views": p.views,
    }
    return JsonResponse(data)


@login_required(login_url='main:login_user')
@require_POST
def add_product_ajax(request):
    raw_name = request.POST.get("name", "")
    name = strip_tags(raw_name).strip()
    description = strip_tags(request.POST.get("description", "")).strip()

    try:
        price = int(request.POST.get("price") or 0)
    except ValueError:
        price = 0

    category = strip_tags(request.POST.get("category", "")).strip()
    thumbnail = request.POST.get("thumbnail", "") or ""
    is_featured = request.POST.get("is_featured") in ("on", "true", "1", "True")

    size = strip_tags(request.POST.get("size", "")).strip()
    color = strip_tags(request.POST.get("color", "")).strip()

    try:
        stock = int(request.POST.get("stock") or 0)
    except ValueError:
        stock = 0

    if not name:
        name = "Untitled Product"

    p = Product.objects.create(
        user=request.user,
        name=name,
        price=price,
        description=description,
        thumbnail=thumbnail,
        category=category,
        is_featured=is_featured,
        stock=stock,
        size=size or "",
        color=color or "",
    )
    return JsonResponse({"status": "created", "id": p.id}, status=201)


@login_required(login_url='main:login_user')
@require_POST
def edit_product_ajax(request, id):
    product = get_object_or_404(Product, pk=id)
    if product.user_id != request.user.id:
        return HttpResponseForbidden("Not allowed")

    name = strip_tags(request.POST.get("name", "")).strip()
    description = strip_tags(request.POST.get("description", "")).strip()

    try:
        price = int(request.POST.get("price") or product.price)
    except ValueError:
        price = product.price

    category = strip_tags(request.POST.get("category", "")).strip()
    thumbnail = request.POST.get("thumbnail", "") or product.thumbnail
    is_featured = request.POST.get("is_featured") in ("on", "true", "1", "True")

    try:
        stock = int(request.POST.get("stock") or product.stock)
    except ValueError:
        stock = product.stock

    if name:
        product.name = name
    product.price = price
    product.description = description
    product.category = category
    product.thumbnail = thumbnail
    product.is_featured = is_featured
    product.stock = stock
    product.save()

    return JsonResponse({"status": "updated", "id": product.id})


@login_required(login_url='main:login_user')
@require_POST
def delete_product_ajax(request, id):
    product = get_object_or_404(Product, pk=id)
    if product.user_id != request.user.id:
        return HttpResponseForbidden("Not allowed")
    product.delete()
    return JsonResponse({"status": "deleted", "id": id})


def show_xml(request):
    product_list = Product.objects.all()
    xml_data = serializers.serialize("xml", product_list)
    return HttpResponse(xml_data, content_type="application/xml")


def show_json(request):
    product_list = Product.objects.all()
    json_data = serializers.serialize("json", product_list)
    return HttpResponse(json_data, content_type="application/json")


def show_xml_by_id(request, product_id):
    try:
        product_list = Product.objects.filter(pk=product_id)
        xml_data = serializers.serialize("xml", product_list)
        return HttpResponse(xml_data, content_type="application/xml")
    except Product.DoesNotExist:
        return HttpResponse(status=404)


def show_json_by_id(request, product_id):
    try:
        product_obj = Product.objects.get(pk=product_id)
        json_data = serializers.serialize("json", [product_obj])
        return HttpResponse(json_data, content_type="application/json")
    except Product.DoesNotExist:
        return HttpResponse(status=404)

def proxy_image(request):
    image_url = request.GET.get('url')
    if not image_url:
        return HttpResponse('No URL provided', status=400)
    
    try:
        # Fetch image from external source
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        
        # Return the image with proper content type
        return HttpResponse(
            response.content,
            content_type=response.headers.get('Content-Type', 'image/jpeg')
        )
    except requests.RequestException as e:
        return HttpResponse(f'Error fetching image: {str(e)}', status=500)

@csrf_exempt
def create_product_flutter(request):
    if request.method == 'POST':
        
        # 1. VALIDASI AUTENTIKASI (WAJIB!)
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": "Autentikasi gagal. Silakan login terlebih dahulu."}, 
                status=403
            )

        try:
            data = json.loads(request.body)

            # 2. AMBIL DATA DAN KONVERSI TIPE DATA
            name = strip_tags(data.get("name", ""))
            description = strip_tags(data.get("description", ""))
            thumbnail = data.get("thumbnail", "")
            category = data.get("category", "")
            color = data.get("color", "")
            size = data.get("size", "tidak ada")

            # Konversi String ke tipe data yang benar
            price = int(data.get("price"))
            stock = int(data.get("stock"))
            is_featured = data.get("is_featured", "false").lower() == 'true'

            # Validasi sederhana
            if not name or not category:
                return JsonResponse({"status": "error", "message": "Nama dan Kategori wajib diisi."}, status=400)

            # 3. BUAT PRODUK BARU
            new_product = Product.objects.create(
                name=name,
                price=price,
                description=description,
                thumbnail=thumbnail,
                category=category,
                is_featured=is_featured,
                stock=stock,
                color=color,
                size=size,
                user=request.user  # 4. MASUKKAN USER YANG SEDANG LOGIN
            )

            # Return success response (status 201 Created)
            return JsonResponse({"status": "success", "message": "Product successfully added!"}, status=201)

        except (ValueError, TypeError):
            # Error jika konversi int() gagal (misal data.get("price") adalah "abc")
            return JsonResponse({"status": "error", "message": "Data tidak valid. Harga dan Stok harus angka."}, status=400)
        except Exception as e:
            # Menangkap semua error lain (misal IntegrityError)
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "error", "message": "Invalid request method!"}, status=405)


@csrf_exempt
def edit_product_flutter(request, id):
    if request.method == 'POST':
        # 1. VALIDASI AUTENTIKASI
        if not request.user.is_authenticated:
            return JsonResponse(
                {"status": "error", "message": "Autentikasi gagal. Silakan login terlebih dahulu."}, 
                status=403
            )

        try:
            product = get_object_or_404(Product, pk=id)
            
            # 2. CEK APAKAH USER ADALAH OWNER
            if product.user_id != request.user.id:
                return JsonResponse(
                    {"status": "error", "message": "Not allowed. You can only edit your own products."}, 
                    status=403
                )

            # 3. PARSE JSON DATA
            data = json.loads(request.body)

            # 4. AMBIL DAN UPDATE DATA
            name = strip_tags(data.get("name", "")).strip()
            description = strip_tags(data.get("description", "")).strip()
            thumbnail = data.get("thumbnail", "")
            category = strip_tags(data.get("category", "")).strip()
            color = data.get("color", "")
            size = data.get("size", "")

            try:
                price = int(data.get("price", product.price))
            except (ValueError, TypeError):
                price = product.price

            try:
                stock = int(data.get("stock", product.stock))
            except (ValueError, TypeError):
                stock = product.stock

            is_featured = data.get("is_featured", "false").lower() == 'true'

            # 5. UPDATE PRODUCT
            if name:
                product.name = name
            product.price = price
            product.description = description
            product.thumbnail = thumbnail
            product.category = category
            product.color = color
            product.size = size
            product.is_featured = is_featured
            product.stock = stock
            product.save()

            return JsonResponse({"status": "updated", "id": product.id, "message": "Product successfully updated!"}, status=200)

        except Product.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Product not found."}, status=404)
        except (ValueError, TypeError) as e:
            return JsonResponse({"status": "error", "message": f"Data tidak valid: {str(e)}"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"status": "error", "message": "Invalid request method!"}, status=405)