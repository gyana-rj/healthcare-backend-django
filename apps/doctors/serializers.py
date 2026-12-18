from rest_framework import serializers

from apps.patients.serializers import PHONE_RE

from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.email")

    class Meta:
        model = Doctor
        fields = (
            "id", "name", "specialization", "email", "phone",
            "years_of_experience", "created_by", "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_by", "created_at", "updated_at")

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError("Name cannot be blank.")
        return value.strip()

    def validate_email(self, value):
        return value.lower()

    def validate_phone(self, value):
        if value and not PHONE_RE.match(value):
            raise serializers.ValidationError("Enter a valid phone number.")
        return value

    def validate_years_of_experience(self, value):
        if value > 80:
            raise serializers.ValidationError("Years of experience looks invalid.")
        return value
