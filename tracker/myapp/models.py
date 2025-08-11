from django.db import models

# Create your models here.
class FoodItem(models.Model):
    name= models.CharField(max_length=100)
    calories = models.IntegerField()
    quantity = models.FloatField()

    def __str__(self):
        return f"{self.name} - {self.calories} calories per {self.quantity}g"