from django.db import models
from django.contrib.auth.models import User

class Calculation(models.Model):
    """
    Stores information about each calculation performed.
    """
    num1 = models.FloatField()
    num2 = models.FloatField()
    operation = models.CharField(max_length=20, choices=[
        ('add', 'Addition'),
        ('subtract', 'Subtraction'),
        ('multiply', 'Multiplication'),
        ('divide', 'Division'),
    ])
    result = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.num1} {self.operation} {self.num2} = {self.result}"