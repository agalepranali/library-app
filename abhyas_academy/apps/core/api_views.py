from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.shortcuts import get_object_or_404
from .models import Gallery
import uuid

class GalleryListAPIView(APIView):
    """
    GET  /api/gallery/ - list all published gallery items (All users)
    POST /api/gallery/ - upload new gallery item (Admin only)
    """
    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated()]

    def get(self, request):
        gallery_items = Gallery.objects.filter(is_published=True).order_by('display_order', '-upload_date')
        data = []
        for item in gallery_items:
            data.append({
                'id': str(item.id),
                'title': item.title,
                'description': item.description,
                'category': item.category,
                'image_url': item.image.url if item.image else None,
                'upload_date': item.upload_date,
            })
        return Response(data)

    def post(self, request):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
        
        data = request.data
        if 'image' not in request.FILES:
            return Response({'error': 'No image provided.'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            item = Gallery.objects.create(
                title=data.get('title', 'Untitled'),
                description=data.get('description', ''),
                category=data.get('category', 'events'),
                image=request.FILES['image'],
                uploaded_by=request.user,
                is_published=True
            )
            return Response({
                'message': 'Image uploaded successfully.',
                'id': str(item.id),
                'image_url': item.image.url
            }, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class GalleryDetailAPIView(APIView):
    """
    DELETE /api/gallery/<id>/ - delete gallery item (Admin only)
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        if not (request.user.is_staff or getattr(request.user, 'role', '') == 'admin'):
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)
            
        item = get_object_or_404(Gallery, id=item_id)
        item.delete()
        return Response({'message': 'Image deleted successfully.'})
