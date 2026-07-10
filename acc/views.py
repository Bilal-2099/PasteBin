from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from .serializers import RegisterSerializer
from drf_spectacular.utils import extend_schema, OpenApiTypes, OpenApiResponse, inline_serializer
from rest_framework import serializers

class RegisterView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        summary="Register a new user",
        request=RegisterSerializer,
        responses={
            201: inline_serializer(
                name='RegisterSuccessResponse',
                fields={
                    'message': serializers.CharField(),
                    'user': RegisterSerializer()
                }
            ),
            400: OpenApiResponse(description="Bad Request: Validation errors.")
        }
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "User registered successfully!", "user": serializer.data}, 
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        summary="User Login",
        description="Authenticate via email and password to receive JWT access and refresh tokens.",
        request=inline_serializer(
            name='LoginRequest',
            fields={
                'email': serializers.EmailField(),
                'password': serializers.CharField()
            }
        ),
        responses={
            200: inline_serializer(
                name='LoginSuccessResponse',
                fields={
                    'message': serializers.CharField(),
                    'tokens': inline_serializer(
                        name='TokenPair',
                        fields={
                            'refresh': serializers.CharField(),
                            'access': serializers.CharField()
                        }
                    ),
                    'user': inline_serializer(
                        name='LoginUserData',
                        fields={
                            'email': serializers.EmailField(),
                            'name': serializers.CharField()
                        }
                    )
                }
            ),
            400: OpenApiResponse(description="Missing email or password."),
            401: OpenApiResponse(description="Invalid credentials.")
        }
    )
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {"error": "Please provide both email and password."}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(request, username=email, password=password)

        if user is not None:
            refresh = RefreshToken.for_user(user)
            
            return Response({
                "message": "Login successful!",
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
                "user": {
                    "email": user.email,
                    "name": user.name
                }
            }, status=status.HTTP_200_OK)
        else:
            return Response(
                {"error": "Invalid credentials."}, 
                status=status.HTTP_401_UNAUTHORIZED
            )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="User Logout",
        description="Blacklists the provided refresh token to invalidate the session.",
        request=inline_serializer(
            name='LogoutRequest',
            fields={
                'refresh': serializers.CharField()
            }
        ),
        responses={
            205: OpenApiResponse(response=None, description="Logout successful! Token blacklisted."),
            400: OpenApiResponse(description="Token is missing, invalid, or already expired.")
        }
    )
    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if not refresh_token:
                return Response(
                    {"error": "Refresh token is required."}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response(
                {"message": "Logout successful!"}, 
                status=status.HTTP_205_RESET_CONTENT
            )
        except TokenError:
            return Response(
                {"error": "Token is invalid or already expired."}, 
                status=status.HTTP_400_BAD_REQUEST
            )