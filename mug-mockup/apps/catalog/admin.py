from django.contrib import admin

from .models import MugTemplate, MugAngle


class MugAngleInline(admin.TabularInline):

    model = MugAngle
    extra = 1


@admin.register(MugTemplate)
class MugTemplateAdmin(admin.ModelAdmin):

    list_display = [
        "name",
        "capacity_oz",
        "is_active"
    ]

    inlines = [MugAngleInline]


@admin.register(MugAngle)
class MugAngleAdmin(admin.ModelAdmin):

    list_display = [
        "name",
        "template",
        "angle_type",
        "is_active"
    ]

    list_filter = [
        "angle_type",
        "is_active"
    ]