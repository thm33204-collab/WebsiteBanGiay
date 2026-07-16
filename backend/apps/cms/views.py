from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .models import Banner, StaticPage, Testimonial, SiteSetting
from .serializers import BannerSerializer, StaticPageSerializer, TestimonialSerializer, NewsletterSubscribeSerializer, SiteSettingSerializer


class BannerListView(generics.ListAPIView):
    serializer_class = BannerSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Banner.objects.filter(is_active=True)
        position = self.request.query_params.get('position')
        if position:
            qs = qs.filter(position=position)
        return qs


class StaticPageDetailView(generics.RetrieveAPIView):
    serializer_class = StaticPageSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        return StaticPage.objects.filter(is_active=True)


class TestimonialListView(generics.ListAPIView):
    serializer_class = TestimonialSerializer
    permission_classes = [AllowAny]
    queryset = Testimonial.objects.filter(is_active=True)


@api_view(['POST'])
@permission_classes([AllowAny])
def newsletter_subscribe_view(request):
    serializer = NewsletterSubscribeSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response({'message': 'Đăng ký nhận tin thành công!'}, status=status.HTTP_201_CREATED)
