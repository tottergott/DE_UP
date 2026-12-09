from datetime import date, timedelta
from django.db import models
from django.db.models import Sum


class Category(models.Model):
    category_id = models.AutoField(primary_key=True)
    category_name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'categories'

    def __str__(self):
        return self.category_name or ""


class Subcategory(models.Model):
    subcategory_id = models.AutoField(primary_key=True)
    category = models.ForeignKey(Category, models.DO_NOTHING, blank=True, null=True)
    subcategory_name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'subcategories'

    def __str__(self):
        return self.subcategory_name or ""


class Manufacturer(models.Model):
    manufacturer_id = models.AutoField(primary_key=True)
    manufacturer_name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'manufacturers'

    def __str__(self):
        return self.manufacturer_name or ""


class Product(models.Model):
    product_id = models.AutoField(primary_key=True)
    sku = models.TextField(blank=True, null=True)
    subcategory = models.ForeignKey(Subcategory, models.DO_NOTHING)
    manufacturer = models.ForeignKey(Manufacturer, models.DO_NOTHING)
    product_name = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    material = models.TextField(blank=True, null=True)
    base_price = models.IntegerField(blank=True, null=True)
    image_path = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'products'

    def __str__(self):
        return self.product_name or ""

    @property
    def category(self):
        return self.subcategory.category if self.subcategory else None

    @property
    def count(self):
        total = self.stockitem_set.aggregate(total=Sum('available_quantity'))['total']
        return total or 0

    @property
    def count_as_word(self):
        if self.count > 5:
            return "Много"
        return "Мало"

    @property
    def bg_class(self):
        if self.count <= 3:
            return "low-stock"
        return ""

    @property
    def has_prev_month_orders(self):
        today = date.today()
        first_of_this = today.replace(day=1)
        last_of_prev = first_of_this - timedelta(days=1)
        first_of_prev = last_of_prev.replace(day=1)
        return OrderItem.objects.filter(
            stock_item__product=self,
            order__order_date__range=(first_of_prev, last_of_prev),
        ).exists()

    @property
    def discounted_price(self):
        return round((self.base_price or 0) * 0.75)

    @property
    def actual_price(self):
        return self.base_price if self.has_prev_month_orders else self.discounted_price


class Variant(models.Model):
    variant_id = models.AutoField(primary_key=True)
    variant_name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'variants'

    def __str__(self):
        return self.variant_name or ""


class StockItem(models.Model):
    stock_item_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, models.DO_NOTHING)
    variant = models.ForeignKey(Variant, models.DO_NOTHING)
    available_quantity = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'stock_items'

    def __str__(self):
        return f"{self.product} ({self.variant}) — {self.available_quantity} шт."


class Role(models.Model):
    role_id = models.AutoField(primary_key=True)
    role_name = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'roles'

    def __str__(self):
        return self.role_name or ""


class User(models.Model):
    user_id = models.AutoField(primary_key=True)
    last_name = models.TextField(blank=True, null=True)
    first_name = models.TextField(blank=True, null=True)
    middle_name = models.TextField(blank=True, null=True)
    login = models.TextField(blank=True, null=True)
    role = models.ForeignKey(Role, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'users'

    def __str__(self):
        return " ".join(part for part in (self.last_name, self.first_name, self.middle_name) if part)


class Orders(models.Model):
    order_id = models.AutoField(primary_key=True)
    order_number = models.IntegerField(blank=True, null=True, verbose_name="Номер заказа")
    order_date = models.DateField(blank=True, null=True, verbose_name="Дата заказа")
    client = models.ForeignKey(User, models.DO_NOTHING, blank=True, null=True, verbose_name="Пользователь")

    class Meta:
        managed = False
        db_table = 'orders'
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self):
        return f"Заказ {self.order_number or self.pk} от {self.order_date}"

    @property
    def total_sum(self):
        total_sum = 0
        for oi in self.orderitem_set.all():
            if oi.quantity and oi.unit_price:
                total_sum += oi.quantity * oi.unit_price
        return total_sum


class OrderItem(models.Model):
    order_item_id = models.AutoField(primary_key=True)
    order = models.ForeignKey(Orders, models.DO_NOTHING)
    stock_item = models.ForeignKey(StockItem, models.DO_NOTHING)
    quantity = models.IntegerField(blank=True, null=True)
    unit_price = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'order_items'

    def __str__(self):
        return f"{self.stock_item} - {self.unit_price} руб."
