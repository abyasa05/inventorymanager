import json
import uuid
from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Product
from inventory.tasks import create_product_in_db_task, update_product_in_db_task, delete_product_from_db_task

@login_required
def dashboard_view(request):
    # Fetch all products from the database
    products = Product.objects.all().order_by('-id') 
    
    return render(request, 'dashboard.html', {'products': products})

@login_required
@require_POST
def add_product_api(request):
    try:
        # Parse the incoming JSON payload from the frontend Fetch request
        data = json.loads(request.body)
        
        # GENERATE THE UUID UPFRONT
        new_product_id = uuid.uuid4()
        
        # Prepare the data package for the Celery worker.
        product_payload = {
            'id': str(new_product_id),
            'name': data.get('name'),
            'price': data.get('price'),
            'quantity': data.get('quantity')
        }
        
        # Hand off to RabbitMQ)
        create_product_in_db_task.delay(product_payload, request.user.id)
        
        # Return the 202 Accepted status and the generated ID to the frontend
        return JsonResponse({
            "status": "Processing",
            "id": str(new_product_id),
            "message": "Product creation sent to background queue."
        }, status=202)
        
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format."}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def check_product_status(request, product_id):
    # Try to find the product in the DB
    exists = Product.objects.filter(id=product_id).exists()
    
    if exists:
        return JsonResponse({"status": "completed"})
    else:
        # If the worker is still "thinking", return pending
        return JsonResponse({"status": "pending"})

@login_required
@require_POST
def edit_product_api(request, product_id):
    try:
        data = json.loads(request.body)
        
        # Prepare the update payload
        update_payload = {
            'id': str(product_id),
            'name': data.get('name'),
            'price': data.get('price'),
            'quantity': data.get('quantity')
        }
        
        # Hand off to the same Inventory Worker (or a specialized edit task)
        update_product_in_db_task.delay(update_payload, request.user.id)
        
        return JsonResponse({
            "status": "Processing",
            "message": "Update initiated."
        }, status=202)
        
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@login_required
@require_POST
def delete_product_api(request, product_id):
    # Tell Celery to kill this record
    delete_product_from_db_task.delay(str(product_id), request.user.id)
    
    # Return 202 immediately
    return JsonResponse({
        "status": "Processing",
        "message": "Deletion initiated."
    }, status=202)