from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.utils import timezone
from .models import Paste
from django.db import models
from .serializers import PasteSerializer

class PasteListCreateView(generics.ListCreateAPIView):
    serializer_class = PasteSerializer
    # AllowAny because anonymous users should be able to see public pastes and create guest pastes
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        now = timezone.now()
        user = self.request.user

        # 1. Base filter: Exclude all expired pastes
        queryset = Paste.objects.filter(
            models.Q(expires_at__gt=now) | models.Q(expires_at__isnull=True)
        )

        # 2. Visibility filter: 
        # - Authenticated users see public pastes + their own private ones.
        # - Anonymous users only see public pastes.
        if user.is_authenticated:
            return queryset.filter(
                models.Q(visibility='public') | models.Q(owner=user)
            )
        return queryset.filter(visibility='public')

    def perform_create(self, serializer):
        # Automatically assign the logged-in user as owner, or None if anonymous
        if self.request.user.is_authenticated:
            serializer.save(owner=self.request.user)
        else:
            serializer.save(owner=None)


class PasteDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Paste.objects.all()
    serializer_class = PasteSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        # Only allow fetching pastes that haven't expired yet
        now = timezone.now()
        return Paste.objects.filter(
            models.Q(expires_at__gt=now) | models.Q(expires_at__isnull=True)
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Check permissions for private pastes
        if instance.visibility == 'private' and instance.owner != request.user:
            return Response(
                {"detail": "You do not have permission to view this private paste."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Increment view count upon successful retrieval
        instance.views += 1
        instance.save(update_fields=['views'])
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def check_object_permissions(self, request, obj):
        super().check_object_permissions(request, obj)
        # RESTRICT Update/Delete: Only the actual owner can edit or delete their paste
        if request.method in ['PUT', 'PATCH', 'DELETE']:
            if obj.owner != request.user:
                self.permission_denied(
                    request, message="You cannot modify a paste that doesn't belong to you."
                )

class MyPasteListView(generics.ListAPIView):
    serializer_class = PasteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Return only pastes where the owner matches the logged-in user
        # (This will show both their public and private pastes)
        return Paste.objects.filter(owner=self.request.user).order_by('-created_at')