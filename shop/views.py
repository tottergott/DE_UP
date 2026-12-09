from datetime import date
from django.db.models import Max, Q
from django.shortcuts import redirect, render
from .models import Category, OrderItem, Orders, Product, StockItem, User


def main_view(request):
    products = Product.objects.select_related('subcategory__category', 'manufacturer').all()

    search_query = request.GET.get("search", "")
    if search_query:
        products = products.filter(
            Q(product_name__icontains=search_query) | Q(description__icontains=search_query)
        )

    category_id = request.GET.get("category", "")
    if category_id and category_id.isdigit():
        products = products.filter(subcategory__category_id=int(category_id))

    ordering = request.GET.get("ordering", "")
    if ordering == "asc":
        products = products.order_by("base_price")
    elif ordering == "desc":
        products = products.order_by("-base_price")

    context = {"products": products, "categories": Category.objects.all()}
    return render(request, "main.html", context)


def login(request):
    context = {}
    if request.method == 'POST':
        user = User.objects.select_related('role').filter(login=request.POST.get('username')).first()
        if user:
            request.session['user_login'] = user.login
            request.session['user_username'] = str(user)
            request.session['user_role'] = user.role.role_name if user.role else ""
            request.session['user_id'] = user.user_id
            return redirect('main')
        context["errors"] = "Такого пользователя не существует"
    return render(request, 'login.html', context)


def logout(request):
    if request.method == "POST":
        request.session.flush()
    return redirect('main')


def product_detail(request, pk):
    product = Product.objects.select_related('subcategory__category', 'manufacturer').filter(product_id=pk).first()
    if product:
        return render(request, "product_detail.html", {"product": product})
    return redirect("main")


def add_to_cart(request):
    if request.method == "POST":
        si_id = request.POST.get("si_id")
        if si_id and si_id.isdigit():
            si = StockItem.objects.filter(stock_item_id=int(si_id)).first()
            if si:
                cart = request.session.get("cart", {})
                key = str(si.stock_item_id)
                si_in_cart = cart.get(key, 0)
                if (si.available_quantity or 0) > si_in_cart:
                    cart[key] = si_in_cart + 1
                    request.session["cart"] = cart
    return redirect("cart")


def cart_view(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for si_id, cart_count in cart.items():
        if not str(si_id).isdigit():
            continue
        si = StockItem.objects.select_related(
            'product__subcategory__category',
            'product__manufacturer',
            'variant',
        ).filter(stock_item_id=int(si_id)).first()
        if si:
            price = si.product.actual_price
            items.append({"si": si, "count": cart_count, "sum": price * cart_count})
            total += price * cart_count

    return render(request, 'cart.html', {'items': items, 'total': total})


def confirm_order(request):
    cart = request.session.get('cart', {})
    if request.method == 'POST' and cart:
        next_number = (Orders.objects.aggregate(max_num=Max('order_number'))['max_num'] or 7000) + 1
        order = Orders.objects.create(
            order_number=next_number,
            order_date=date.today(),
            client_id=request.session.get('user_id'),
        )
        for si_id, cart_count in cart.items():
            if not str(si_id).isdigit():
                continue
            si = StockItem.objects.select_related('product').filter(stock_item_id=int(si_id)).first()
            if si and (si.available_quantity or 0) > 0:
                qty = min(cart_count, si.available_quantity)
                price = si.product.actual_price
                OrderItem.objects.create(
                    order=order,
                    stock_item=si,
                    quantity=qty,
                    unit_price=price,
                )
                si.available_quantity -= qty
                si.save()
        request.session['cart'] = {}
    return redirect("main")


def cancel_order(request):
    request.session["cart"] = {}
    return redirect("main")
