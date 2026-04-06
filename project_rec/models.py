
from django.db import models
from django.contrib.auth.models import User

class SharedExperience(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='experiences')
    company_name = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name='liked_experiences', blank=True)


    def total_likes(self):
        return self.likes.count()

    def __str__(self):
        return f"{self.company_name} - {self.role} (User ID: {self.user_id})"
