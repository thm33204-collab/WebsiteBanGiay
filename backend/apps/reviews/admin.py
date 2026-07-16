from django.contrib import admin
from .models import Review, ReviewImage


class ReviewImageInline(admin.TabularInline):
    model = ReviewImage
    extra = 0


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'verified_purchase', 'is_approved', 'created_at']
    list_filter = ['rating', 'verified_purchase', 'is_approved']
    search_fields = ['product__name', 'user__email', 'body']
    list_editable = ['is_approved']
    inlines = [ReviewImageInline]
    actions = ['approve_reviews', 'hide_reviews']

    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = 'Duyệt đánh giá'

    def hide_reviews(self, request, queryset):
        queryset.update(is_approved=False)
    hide_reviews.short_description = 'Ẩn đánh giá'
