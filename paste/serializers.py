from rest_framework import serializers
from django.utils import timezone
from datetime import datetime
from .models import Paste

class PasteSerializer(serializers.ModelSerializer):
    # Make owner read-only so the frontend can't spoof who created it
    owner = serializers.ReadOnlyField(source='owner.email') 
    password = serializers.CharField(write_only=True, required=False, allow_blank=True, allow_null=True)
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
            'language', 'visibility', 'expires_at', 'is_expired', 'burn_after_reading',
            'created_at', 'updated_at', 'password',
        ]
        read_only_fields = ['views', 'created_at', 'updated_at']

    def to_representation(self, instance):
        """
        Customizes output data dynamically.
        If a paste is password-protected, obfuscate the content.
        """
        representation = super().to_representation(instance)
        
        # If a password exists on this paste object, hide the content field
        if instance.password:
            representation['is_protected'] = True
            representation['content'] = "Protected snippet. Use the unlock endpoint to view."
        else:
            representation['is_protected'] = False
            
        return representation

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