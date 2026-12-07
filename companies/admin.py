from django.contrib import admin
from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'location', 'industry')
    search_fields = ('name', 'location')
    list_filter = ('industry',)