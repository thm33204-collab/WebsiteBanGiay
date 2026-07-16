from rest_framework import serializers
from .models import Review, ReviewImage


class ReviewImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ReviewImage
        fields = ['id', 'image_url', 'alt_text']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image:
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None


class ReviewSerializer(serializers.ModelSerializer):
    images = ReviewImageSerializer(many=True, read_only=True)
    user_name = serializers.SerializerMethodField()
    user_avatar = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            'id', 'rating', 'title', 'body', 'verified_purchase',
            'is_approved', 'helpful_votes', 'user_name', 'user_avatar',
            'images', 'created_at'
        ]
        read_only_fields = ['id', 'verified_purchase', 'is_approved', 'helpful_votes', 'created_at']

    def get_user_name(self, obj):
        return obj.user.full_name or obj.user.email.split('@')[0]

    def get_user_avatar(self, obj):
        try:
            profile = obj.user.profile
            if profile.avatar:
                request = self.context.get('request')
                return request.build_absolute_uri(profile.avatar.url) if request else profile.avatar.url
        except Exception:
            pass
        return None


class CreateReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['rating', 'title', 'body']

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError('Rating phải từ 1 đến 5.')
        return value
