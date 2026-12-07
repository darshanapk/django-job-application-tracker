
from rest_framework import serializers
from companies.models import Company


class CompanySerializer(serializers.ModelSerializer):

    user = serializers.HiddenField(
        default=serializers.CurrentUserDefault()
    )

    applications_count = serializers.IntegerField(
        source='applications.count',
        read_only=True
    )

    class Meta:
        model = Company

        fields = [
            'id',
            'user',
            'name',
            'website',
            'location',
            'industry',
            'description',
            'applications_count',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'applications_count',
            'created_at',
            'updated_at',
        ]

    def validate_name(self, value):

        request = self.context.get('request')

        if request and request.user.is_authenticated:

            queryset = Company.objects.filter(
                user=request.user,
                name__iexact=value.strip()
            )

            if self.instance:
                queryset = queryset.exclude(
                    pk=self.instance.pk
                )

            if queryset.exists():
                raise serializers.ValidationError(
                    "You have already added this company."
                )

        return value.strip()
