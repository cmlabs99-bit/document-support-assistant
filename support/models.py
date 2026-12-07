from django.db import models
from pgvector.django import VectorField

class Document(models.Model):
    class Audience(models.TextChoices):
        CUSTOMER = "customer", "Customer"
        STAFF = "staff", "Staff"

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=200)
    body = models.TextField()
    audience = models.CharField(max_length=8, choices=Audience.choices)
    embedding = VectorField(dimensions=1536, null=True, blank=True)
    
    def __str__(self):
        return self.title
