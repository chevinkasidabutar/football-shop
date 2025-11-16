from django.urls import path
from .views import (
    show_main, create_product, show_product, edit_product, delete_product,
    register, login_user, logout_user,
    show_json, show_xml_by_id, show_json_by_id,
    show_products_json, show_product_json_by_id,
    add_product_ajax, edit_product_ajax, delete_product_ajax,proxy_image, create_product_flutter, edit_product_flutter
)

app_name = 'main'

urlpatterns = [
    path('', show_main, name='show_main'),

    # legacy form pages (optional keep)
    path('create-product/', create_product, name='create_product'),
    path('product/<int:id>/', show_product, name='show_product'),
    path('product/<int:id>/edit/', edit_product, name='edit_product'),
    path('product/<int:id>/delete/', delete_product, name='delete_product'),

    # legacy json/xml
    path('json/', show_json, name='show_json'),
    path('xml/<str:news_id>/', show_xml_by_id, name='show_xml_by_id'),
    path('json/<str:news_id>/', show_json_by_id, name='show_json_by_id'),

    # auth
    path("register/", register, name="register"),
    path("login/", login_user, name="login_user"),
    path("logout/", logout_user, name="logout_user"),

    # AJAX API
    path('api/products/', show_products_json, name='products_json'),
    path('api/products/<int:product_id>/', show_product_json_by_id, name='product_json_by_id'),
    path('api/products/add/', add_product_ajax, name='add_product_ajax'),
    path('api/products/<int:id>/edit/', edit_product_ajax, name='edit_product_ajax'),
    path('api/products/<int:id>/delete/', delete_product_ajax, name='delete_product_ajax'),
    path('proxy-image/', proxy_image, name='proxy_image'),
    path('create-flutter/', create_product_flutter, name='create_product_flutter'),
    path('edit-flutter/<int:id>/', edit_product_flutter, name='edit_product_flutter'),

]
