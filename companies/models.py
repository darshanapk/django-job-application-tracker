
from django.db import models
from django.contrib.auth.models import User


class Company(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='companies'
    )

    name = models.CharField(max_length=200)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    industry = models.CharField(max_length=150, blank=True)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'name'],
                name='unique_company_per_user'
            )
        ]

    def __str__(self):
        return self.name
