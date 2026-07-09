from rest_framework import serializers
from django.utils import timezone
from datetime import datetime
from .models import Paste

class PasteSerializer(serializers.ModelSerializer):
    # Make owner read-only so the frontend can't spoof who created it
    owner = serializers.ReadOnlyField(source='owner.email') 
    is_expired = serializers.SerializerMethodField()
    
    expires_at = serializers.DateTimeField(
        input_formats=['%d:%m:%Y'], 
        required=False, 
        allow_null=True
    )

    class Meta:
        model = Paste
        fields = [
            'id', 'owner', 'title', 'views', 'content', 'slug',
            'language', 'visibility', 'expires_at', 'is_expired',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['views', 'created_at', 'updated_at']

    def get_is_expired(self, obj):
        from django.utils import timezone
        if obj.expires_at and obj.expires_at < timezone.now():
            return True
        return False

    def validate_expires_at(self, value):
        """
        Ensure the expiration date is strictly in the future.
        """
        if value is not None:
            # Django handles timezone conversion if USE_TZ=True in settings.py,
            # but we should ensure we're comparing it right.
            if timezone.is_naive(value):
                value = timezone.make_aware(value, timezone.get_current_timezone())
                
            if value <= timezone.now():
                raise serializers.ValidationError("The expiration date must be in the future.")
        return value