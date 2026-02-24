import json
from django.http import JsonResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt
from .models import Product

def _product_to_dict(p: Product) -> dict:
    return {
        "id": p.id,
        "name": p.name,
        "price": str(p.price),
        "stock": p.stock,
        "created_at": p.created_at.isoformat(),
    }

@csrf_exempt
def products_collection(request):
    # /api/products/
    if request.method == "GET":
        print("GET -> Listar productos")
        products = Product.objects.all().order_by("-id")
        data = [_product_to_dict(p) for p in products]
        return JsonResponse({"results": data}, status=200)

    if request.method == "POST":
        print("POST -> Crear producto")
        try:
            body = json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return JsonResponse({"error": "JSON inválido"}, status=400)

        name = body.get("name")
        price = body.get("price")
        stock = body.get("stock", 0)

        if not name or price is None:
            return JsonResponse({"error": "Campos requeridos: name, price"}, status=400)

        product = Product.objects.create(
            name=name,
            price=price,
            stock=stock,
        )
        return JsonResponse(_product_to_dict(product), status=201)

    return HttpResponseNotAllowed(["GET", "POST"])

@csrf_exempt
def product_detail(request, pk: int):
    # /api/products/<id>/
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return JsonResponse({"error": "Producto no encontrado"}, status=404)

    if request.method == "GET":
        print("GET -> Consultar producto", pk)
        return JsonResponse(_product_to_dict(product), status=200)

    if request.method == "PUT":
        print("PUT -> Actualizar producto", pk)
        try:
            body = json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return JsonResponse({"error": "JSON inválido"}, status=400)

        # Actualización total/parcial (aquí la dejamos flexible)
        if "name" in body:
            product.name = body["name"]
        if "price" in body:
            product.price = body["price"]
        if "stock" in body:
            product.stock = body["stock"]

        product.save()
        return JsonResponse(_product_to_dict(product), status=200)

    if request.method == "DELETE":
        print("DELETE -> Borrar producto", pk)
        product.delete()
        return JsonResponse({"deleted": True, "id": pk}, status=200)

    return HttpResponseNotAllowed(["GET", "PUT", "DELETE"])