import requests
import logging
from django.conf import settings
from .models import ProductCache, ProductVariant, PriceTier

logger = logging.getLogger(__name__)


# RapidAPI Configuration
# These should be set in Django settings or environment variables
RAPIDAPI_KEY = getattr(settings, 'RAPIDAPI_KEY', '4cfb2e2a7bmsh7768cc151a646bap1bd598jsn2c70b339e76a')


class RapidAPIError(Exception):
    """Custom exception for RapidAPI errors"""
    pass


def fetch_1688_image_sourcing(image_url):
    """
    1688 Image Sourcing Handler
    Endpoint: https://1688-product3.p.rapidapi.com/getimage
    Method: GET
    Accepts an image URL string parameter, fetches matching factory product arrays,
    and parses the data structural map down to our local database schema.
    """
    url = "https://1688-product3.p.rapidapi.com/getimage"
    
    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": "1688-product3.p.rapidapi.com",
        "x-rapidapi-key": RAPIDAPI_KEY,
    }
    
    querystring = {"url": image_url}
    
    try:
        response = requests.get(url, headers=headers, params=querystring, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        import json
        with open('1688_debug.json', 'w') as f:
            json.dump(data, f, indent=4)
            
        # Parse and save to database
        saved_products = []
        if data and 'data' in data:
            for item in data['data']:
                try:
                    # Check if product already exists
                    product_id = str(item.get('product_id', ''))
                    if not product_id:
                        continue
                    
                    product, created = ProductCache.objects.update_or_create(
                        product_id=product_id,
                        defaults={
                            'source_platform': '1688',
                            'title_en': item.get('title_en', ''),
                            'main_image': item.get('main_image', ''),
                        }
                    )
                    
                    # Handle variants if present
                    if 'variants' in item:
                        for variant_data in item['variants']:
                            ProductVariant.objects.update_or_create(
                                product=product,
                                sku=variant_data.get('sku', ''),
                                defaults={
                                    'attributes': variant_data.get('attributes', {}),
                                    'stock': variant_data.get('stock', 0),
                                }
                            )
                    
                    # Handle price tiers if present
                    if 'price_tiers' in item:
                        for tier_data in item['price_tiers']:
                            PriceTier.objects.update_or_create(
                                product=product,
                                min_quantity=tier_data.get('min_quantity', 1),
                                defaults={
                                    'price_cny': tier_data.get('price_cny', 0),
                                }
                            )
                    
                    saved_products.append(product)
                    logger.info(f"{'Created' if created else 'Updated'} 1688 product: {product_id}")
                    
                except Exception as e:
                    logger.error(f"Error processing 1688 product item: {e}")
                    continue
        
        return saved_products
        
    except requests.exceptions.RequestException as e:
        logger.error(f"1688 API request failed: {e}")
        raise RapidAPIError(f"Failed to fetch 1688 image sourcing: {str(e)}")
    except Exception as e:
        logger.error(f"1688 data parsing failed: {e}")
        raise RapidAPIError(f"Failed to parse 1688 data: {str(e)}")


def fetch_pinduoduo_batch_items(goods_ids):
    """
    Pinduoduo Batch Items Fetcher
    Endpoint: https://pinduoduo-data-service.p.rapidapi.com/Good/GoodsBasic.ashx
    Method: GET
    Accepts comma-separated goods_ids strings, runs a single batch request,
    and saves the product parameters directly into the MySQL database models.
    """
    url = "https://pinduoduo-data-service.p.rapidapi.com/Good/GoodsBasic.ashx"
    
    headers = {
        "Content-Type": "application/json",
        "x-rapidapi-host": "pinduoduo-data-service.p.rapidapi.com",
        "x-rapidapi-key": RAPIDAPI_KEY,
    }
    
    querystring = {"goods_ids": goods_ids}
    
    try:
        response = requests.get(url, headers=headers, params=querystring, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        import json
        with open('pdd_debug.json', 'w') as f:
            json.dump(data, f, indent=4)
            
        # Parse and save to database
        saved_products = []
        if data and 'goods_list' in data:
            for item in data['goods_list']:
                try:
                    # Check if product already exists
                    product_id = str(item.get('goods_id', ''))
                    if not product_id:
                        continue
                    
                    product, created = ProductCache.objects.update_or_create(
                        product_id=product_id,
                        defaults={
                            'source_platform': 'pinduoduo',
                            'title_en': item.get('goods_name', ''),
                            'main_image': item.get('goods_image_url', ''),
                        }
                    )
                    
                    # Handle variants if present
                    if 'sku_list' in item:
                        for variant_data in item['sku_list']:
                            ProductVariant.objects.update_or_create(
                                product=product,
                                sku=variant_data.get('sku_id', ''),
                                defaults={
                                    'attributes': {
                                        'color': variant_data.get('color', ''),
                                        'size': variant_data.get('size', ''),
                                    },
                                    'stock': variant_data.get('stock', 0),
                                }
                            )
                    
                    # Handle price tiers if present
                    if 'price_tiers' in item:
                        for tier_data in item['price_tiers']:
                            PriceTier.objects.update_or_create(
                                product=product,
                                min_quantity=tier_data.get('min_quantity', 1),
                                defaults={
                                    'price_cny': tier_data.get('price_cny', 0),
                                }
                            )
                    
                    saved_products.append(product)
                    logger.info(f"{'Created' if created else 'Updated'} Pinduoduo product: {product_id}")
                    
                except Exception as e:
                    logger.error(f"Error processing Pinduoduo product item: {e}")
                    continue
        
        return saved_products
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Pinduoduo API request failed: {e}")
        raise RapidAPIError(f"Failed to fetch Pinduoduo batch items: {str(e)}")
    except Exception as e:
        logger.error(f"Pinduoduo data parsing failed: {e}")
        raise RapidAPIError(f"Failed to parse Pinduoduo data: {str(e)}")


def get_exchange_rate():
    """
    Get the current exchange rate for USD to SLSH
    This can be updated to fetch from an API or database
    """
    # Default exchange rate: 1 USD = 8,500 SLSH
    # This can be made dynamic by fetching from an API or storing in database
    return getattr(settings, 'USD_TO_SLSH_RATE', 8500)


def convert_usd_to_slsh(usd_amount):
    """
    Convert USD amount to SLSH using the current exchange rate
    """
    rate = get_exchange_rate()
    return round(usd_amount * rate, 2)


def convert_slsh_to_usd(slsh_amount):
    """
    Convert SLSH amount to USD using the current exchange rate
    """
    rate = get_exchange_rate()
    return round(slsh_amount / rate, 2)
