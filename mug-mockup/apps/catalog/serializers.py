from rest_framework import serializers
from .models import MugTemplate, MugAngle


class MugAngleSerializer(serializers.ModelSerializer):
    class Meta:
        model = MugAngle
        fields = "__all__"


class MugTemplateSerializer(serializers.ModelSerializer):
    angles = MugAngleSerializer(many=True, read_only=True)

    class Meta:
        model = MugTemplate
        fields = "__all__"