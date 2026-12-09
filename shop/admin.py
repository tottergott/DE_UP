from django.contrib import admin
from shop.models import OrderItem, Orders


class OrderItemInLine(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Orders)
class OrderAdmin(admin.ModelAdmin):
    def total_sum_display(self, obj):
        return obj.total_sum

    total_sum_display.short_description = "Общая сумма (руб.)"

    inlines = [OrderItemInLine]

    list_display = ["order_id", "order_number", "order_date", "client", "total_sum_display"]

    readonly_fields = ["total_sum_display"]

    fieldsets = (
        ("Основная информация", {"fields": ["order_number", "order_date", "client"]}),
        ("Сумма заказа", {"fields": ["total_sum_display"]}),
    )
