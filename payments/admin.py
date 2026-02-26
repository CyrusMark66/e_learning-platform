from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'course', 'amount', 'created_at', 'status')
    list_filter = ('status',)
    search_fields = ('student__username', 'course__title', 'reference')
