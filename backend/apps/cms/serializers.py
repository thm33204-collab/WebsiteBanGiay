from rest_framework import serializers
from .models import Banner, StaticPage, Testimonial, NewsletterSubscriber, SiteSetting


class BannerSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    image_mobile_url = serializers.SerializerMethodField()

    class Meta:
        model = Banner
        fields = [
            'id', 'title', 'subtitle', 'image_url', 'image_mobile_url',
            'cta_text', 'cta_url', 'position', 'order', 'bg_color', 'text_color'
        ]

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None

    def get_image_mobile_url(self, obj):
        if obj.image_mobile:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.image_mobile.url) if request else obj.image_mobile.url
        return None


class StaticPageSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaticPage
        fields = ['id', 'title', 'slug', 'content', 'meta_title', 'meta_description']


class TestimonialSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = Testimonial
        fields = ['id', 'name', 'avatar_url', 'position', 'body', 'rating', 'order']

    def get_avatar_url(self, obj):
        if obj.avatar:
            request = self.context.get('request')
            return request.build_absolute_uri(obj.avatar.url) if request else obj.avatar.url
        return None


class NewsletterSubscribeSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def create(self, validated_data):
        subscriber, _ = NewsletterSubscriber.objects.get_or_create(email=validated_data['email'])
        if not subscriber.is_active:
            subscriber.is_active = True
            subscriber.save(update_fields=['is_active'])
        return subscriber


class SiteSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSetting
        fields = ['key', 'value']
