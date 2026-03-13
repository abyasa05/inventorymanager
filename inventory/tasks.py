# inventory/tasks.py
from celery import shared_task
from products.models import Product
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import time

def notify_user(user_id, action, product_id, extra_data=None):
    """Helper function to send a WebSocket message"""
    channel_layer = get_channel_layer()
    payload = {
        "type": "send_ui_update", # Matches method in consumers.py
        "action": action,
        "product_id": str(product_id),
    }
    if extra_data:
        payload.update(extra_data)

    async_to_sync(channel_layer.group_send)(
        f"user_{user_id}",
        payload
    )

@shared_task
def create_product_in_db_task(product_payload, user_id):
    time.sleep(2)
    product_id = product_payload['id']
    
    try:
        # Simulate a slow 2-second database transaction
        time.sleep(2)
        
        # Write to the Database
        product = Product.objects.create(
            id=product_id,
            name=product_payload['name'],
            price=product_payload['price'],
            quantity=product_payload['quantity']
        )
        
        notify_user(user_id, 'created', product_id, {
            "name": product.name,
            "price": str(product.price),
            "quantity": product.quantity
        })
        return f"Created {product_id}"
    
    except Exception as e:
        notify_user(user_id, 'error', product_id, {"message": str(e)})
        return f"Failed to create {product_id}: {str(e)}"

@shared_task
def update_product_in_db_task(update_payload, user_id):
    time.sleep(2) # Simulate processing delay
    product_id = update_payload['id']
    
    try:
        product = Product.objects.get(id=product_id)
        product.name = update_payload.get('name', product.name)
        product.price = update_payload.get('price', product.price)
        product.quantity = update_payload.get('quantity', product.quantity)
        product.save()

        notify_user(user_id, 'updated', product_id, {
            "name": product.name,
            "price": str(product.price),
            "quantity": product.quantity
        })
        return f"Updated {product_id}"
    
    except Product.DoesNotExist:
        notify_user(user_id, 'error', product_id, {"message": "Product not found"})
        return f"Error: Product {product_id} not found."

@shared_task
def delete_product_from_db_task(product_id, user_id):
    time.sleep(2) # Artificial delay to see the UI "Deleting..." state
    try:
        product = Product.objects.get(id=product_id)
        product.delete()

        notify_user(user_id, 'deleted', product_id)
        return f"Deleted {product_id}"
    
    except Product.DoesNotExist:
        notify_user(user_id, 'deleted', product_id, {"message": "Product not found"})
        return f"Product {product_id} already gone."