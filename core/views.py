from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from .models import Order, ProductCache
from .services import get_exchange_rate, convert_usd_to_slsh, fetch_1688_image_sourcing, fetch_pinduoduo_batch_items


def generate_zaad_ussd_string(amount_slsh):
    """
    ZAAD Automation Engine
    Generate dynamic string matching Telesom standard format: *880*4008657*[Dynamic_Amount_Calculated]#
    """
    merchant_code = getattr(settings, 'ZAAD_MERCHANT_CODE', '4008657')
    # Remove decimal points for USSD (SLSH is typically whole numbers)
    amount_int = int(amount_slsh)
    return f"*880*{merchant_code}*{amount_int}#"


def generate_edahab_ussd_string(amount_slsh):
    """
    eDahab Automation Engine
    Generate the dynamic Somtel equivalent dial string
    """
    merchant_code = getattr(settings, 'EDAHAB_MERCHANT_CODE', '4008657')
    # Remove decimal points for USSD (SLSH is typically whole numbers)
    amount_int = int(amount_slsh)
    return f"*712*{merchant_code}*{amount_int}#"


def calculate_order_totals(total_usd):
    """
    Calculate order totals in both USD and SLSH
    """
    total_slsh = convert_usd_to_slsh(total_usd)
    exchange_rate = get_exchange_rate()
    
    return {
        'total_usd': total_usd,
        'total_slsh': total_slsh,
        'exchange_rate': exchange_rate,
    }


def index(request):
    # Quick cleanup of previous mock data so the real API is triggered
    mock_ids = ['mock_1688_1', 'mock_pdd_1', 'mock_1688_2', 'mock_pdd_2']
    ProductCache.objects.filter(product_id__in=mock_ids).delete()
    
    products = ProductCache.objects.all().prefetch_related('price_tiers')
    if not products.exists():
        # Attempt to auto-fetch default products
        try:
            fetch_1688_image_sourcing("https://lzd-img-global.slatic.net/g/ff/kf/Sfcf5ffd6146e4a55bf3ef9acf327fe05v.jpg")
            fetch_pinduoduo_batch_items("6238377785,84240737491,85077601897")
        except Exception as e:
            with open('error_debug.txt', 'w') as f:
                f.write(str(e))
            
        products = ProductCache.objects.all().prefetch_related('price_tiers')
            
    context = {
        'products': products,
    }
    return render(request, 'index.html', context)


def product_detail(request):
    return render(request, 'product_detail.html')


def logistics(request):
    return render(request, 'logistics.html')


def checkout(request):
    """
    Checkout view with dynamic USSD string generation
    Handles real-time recalculations when checkout total changes
    """
    # Default order total (can be updated from cart/selection)
    total_usd = 12890.00  # Default from template
    
    # Calculate totals
    totals = calculate_order_totals(total_usd)
    
    # Generate USSD strings for both payment methods
    zaad_ussd = generate_zaad_ussd_string(totals['total_slsh'])
    edahab_ussd = generate_edahab_ussd_string(totals['total_slsh'])
    
    context = {
        'total_usd': totals['total_usd'],
        'total_slsh': totals['total_slsh'],
        'exchange_rate': totals['exchange_rate'],
        'zaad_ussd_string': zaad_ussd,
        'edahab_ussd_string': edahab_ussd,
        'zaad_tel_link': f"tel:{zaad_ussd}",
        'edahab_tel_link': f"tel:{edahab_ussd}",
    }
    
    return render(request, 'checkout.html', context)


@csrf_exempt
def api_calculate_ussd(request):
    """
    API endpoint to dynamically recalculate USSD strings
    when checkout total changes based on wholesale quantity adjustments
    """
    if request.method == 'POST':
        try:
            total_usd = float(request.POST.get('total_usd', 0))
            payment_method = request.POST.get('payment_method', 'ZAAD')
            
            # Calculate totals
            totals = calculate_order_totals(total_usd)
            
            # Generate appropriate USSD string based on payment method
            if payment_method == 'ZAAD':
                ussd_string = generate_zaad_ussd_string(totals['total_slsh'])
            elif payment_method == 'EDAHAB':
                ussd_string = generate_edahab_ussd_string(totals['total_slsh'])
            else:
                ussd_string = None
            
            response_data = {
                'success': True,
                'total_usd': totals['total_usd'],
                'total_slsh': totals['total_slsh'],
                'exchange_rate': totals['exchange_rate'],
                'ussd_string': ussd_string,
                'tel_link': f"tel:{ussd_string}" if ussd_string else None,
            }
            
            return JsonResponse(response_data)
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)


@csrf_exempt
def api_process_order(request):
    """
    API endpoint to process order and save to database
    """
    if request.method == 'POST':
        try:
            total_usd = float(request.POST.get('total_usd', 0))
            payment_method = request.POST.get('payment_method', 'ZAAD')
            
            # Calculate totals
            totals = calculate_order_totals(total_usd)
            
            # Generate USSD string
            if payment_method == 'ZAAD':
                ussd_string = generate_zaad_ussd_string(totals['total_slsh'])
            elif payment_method == 'EDAHAB':
                ussd_string = generate_edahab_ussd_string(totals['total_slsh'])
            else:
                ussd_string = ''
            
            # Create order in database
            order = Order.objects.create(
                total_usd=total_usd,
                total_slsh=totals['total_slsh'],
                ussd_string_generated=ussd_string,
                payment_method=payment_method,
                status='PENDING'
            )
            
            response_data = {
                'success': True,
                'order_id': order.id,
                'total_usd': order.total_usd,
                'total_slsh': order.total_slsh,
                'ussd_string': order.ussd_string_generated,
                'status': order.status,
            }
            
            return JsonResponse(response_data)
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=400)
    
    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    }, status=405)
