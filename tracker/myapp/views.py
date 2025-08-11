import os
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db.models import Sum
from .models import FoodItem
from .forms import FoodItemForm

APP_ID = 'cc8a29c0'
API_KEY = 'a90070f11010789cac96cd22d4d83565'

def get_calories(query: str, quantity: float) -> float:
    url = "https://trackapi.nutritionix.com/v2/natural/nutrients"
    headers = {
        "x-app-id": APP_ID,
        "x-app-key": API_KEY,
        "Content-Type": "application/json"
    }
    data = {
        "query": f"{quantity} {query}"
    }

    try:
        resp = requests.post(url, json=data, headers=headers, timeout=10)
        if resp.status_code == 200:
            result = resp.json()
            if result.get("foods"):
                return round(result["foods"][0].get("nf_calories", 0), 2)
            else:
                print("No food items found.")
        else:
            print(f"Nutritionix API error: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(f"Error fetching calories: {e}")

    return 0


def index(request):
   
    today_items = FoodItem.objects.filter()
    total_calories = today_items.aggregate(Sum("calories")).get("calories__sum") or 0

    if request.method == "POST":
        form = FoodItemForm(request.POST)
        if form.is_valid():
            food = form.save(commit=False)
            food.calories = get_calories(food.name, food.quantity)
            food.save()
            return redirect("index")
    else:
        form = FoodItemForm()

    return render(request, "base.html", {
        "form": form,
        "items": today_items,
        "total_calories": total_calories,
    })


def delete_item(request, item_id):
    get_object_or_404(FoodItem, id=item_id).delete()
    return redirect("index")


