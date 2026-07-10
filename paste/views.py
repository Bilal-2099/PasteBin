from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.utils import timezone
from .models import Paste
from django.db import models
from rest_framework.views import APIView
from django.contrib.auth.hashers import check_password
from .serializers import PasteSerializer
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse

class PasteListCreateView(generics.ListCreateAPIView):
    serializer_class = PasteSerializer
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="List all accessible non-expired pastes",
        description=(
            "Returns a list of active pastes. Anonymous users can only see public pastes, "
            "while authenticated users can see public pastes and their own private pastes."
        )
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary="Create a new paste",
        description="Creates a new paste. If authenticated, the user is assigned as the owner."
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def get_queryset(self):
        now = timezone.now()
        user = self.request.user

        queryset = Paste.objects.filter(
            models.Q(expires_at__gt=now) | models.Q(expires_at__isnull=True)
        )

        if user.is_authenticated:
            return queryset.filter(
                models.Q(visibility='public') | models.Q(owner=user)
            )
        return queryset.filter(visibility='public')

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(owner=self.request.user)
        else:
            serializer.save(owner=None)


class PasteDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Paste.objects.all()
    serializer_class = PasteSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'

    @extend_schema(
        summary="Retrieve a specific paste",
        description="Fetches a non-expired paste by its slug string. Increments view count on success.",
        parameters=[
            # This overrides the auto-generated slug param to give it a custom description
            OpenApiParameter(
                name='slug',
                type=str,
                location=OpenApiParameter.PATH,
                description="The unique slug string identifying the paste."
            )
        ],
        responses={
            200: PasteSerializer,
            403: OpenApiResponse(description="Forbidden: This paste is private and you are not the owner."),
            404: OpenApiResponse(description="Not Found: Paste does not exist or has expired.")
        }
    )
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        
        if instance.visibility == 'private' and instance.owner != request.user:
            return Response(
                {"detail": "You do not have permission to view this private paste."},
                status=status.HTTP_403_FORBIDDEN
            )

        instance.views += 1
        instance.save(update_fields=['views'])
        
        serializer = self.get_serializer(instance)
        response_data = serializer.data

        # 2. Check if this paste is set to "Burn on Reading"
        if instance.burn_after_reading:
            instance.delete()  # Poof! It's gone from the database
        else:
            # Otherwise, perform standard view incrementing
            instance.views += 1
            instance.save(update_fields=['views'])

        return Response(response_data)

    @extend_schema(
        summary="Delete a paste (Owner only)", 
        responses={
            204: OpenApiResponse(response=None, description="No Content. Paste successfully deleted."),
            403: OpenApiResponse(response=None, description="Forbidden: You do not own this paste.")
        }
    )
    def delete(self, request, *args, **kwargs): 
        return super().delete(request, *args, **kwargs)
        

    # Adding explicit notes for PUT/PATCH/DELETE documentation
    @extend_schema(summary="Fully update a paste (Owner only)", responses={200: PasteSerializer, 403: OpenApiResponse})
    def put(self, request, *args, **kwargs): return super().put(request, *args, **kwargs)

    @extend_schema(summary="Partially update a paste (Owner only)", responses={200: PasteSerializer, 403: OpenApiResponse})
    def patch(self, request, *args, **kwargs): return super().patch(request, *args, **kwargs)

    @extend_schema(summary="Delete a paste (Owner only)", responses={204: None, 403: OpenApiResponse})
    def delete(self, request, *args, **kwargs): return super().delete(request, *args, **kwargs)

    def get_queryset(self):
        now = timezone.now()
        return Paste.objects.filter(
            models.Q(expires_at__gt=now) | models.Q(expires_at__isnull=True)
        )

    def check_object_permissions(self, request, obj):
        super().check_object_permissions(request, obj)
        if request.method in ['PUT', 'PATCH', 'DELETE']:
            if obj.owner != request.user:
                self.permission_denied(
                    request, message="You cannot modify a paste that doesn't belong to you."
                )


class MyPasteListView(generics.ListAPIView):
    serializer_class = PasteSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="List all pastes owned by the current authenticated user",
        description="Returns an array of both public and private pastes created by the user, sorted newest first."
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        return Paste.objects.filter(owner=self.request.user).order_by('-created_at')



class UnlockPasteView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, slug):
        try:
            paste = Paste.objects.get(slug=slug)
        except Paste.DoesNotExist:
            return Response({"error": "Paste not found."}, status=status.HTTP_404_NOT_FOUND)

        provided_password = request.data.get('password')

        if not paste.password:
            return Response({"message": "This paste is not password protected."}, status=status.HTTP_400_BAD_REQUEST)

        # Check the provided password against the hashed database password
        if check_password(provided_password, paste.password):
            # Passwords match! Return the true content
            serializer = PasteSerializer(paste)
            response_data = serializer.data
            
            # If it's also a burn-after-reading paste, delete it right now!
            if paste.burn_after_reading:
                paste.delete()
            else:
                paste.views += 1
                paste.save(update_fields=['views'])
                
            # Override the obfuscated representation text manually for this successful response
            response_data['content'] = paste.content 
            return Response(response_data, status=status.HTTP_200_OK)
            
        return Response({"error": "Invalid password."}, status=status.HTTP_401_UNAUTHORIZED)