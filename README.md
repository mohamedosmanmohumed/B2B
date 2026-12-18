# SourceFlow B2B Platform

A Django-based B2B sourcing and logistics platform with a modern design system, integrated with RapidAPI for product sourcing and dynamic USSD payment processing.

## Setup Instructions

### 1. Database Setup (XAMPP MySQL)

Before running the application, you need to create the MySQL database:

1. Start XAMPP and ensure MySQL is running
2. Open phpMyAdmin (usually at http://localhost/phpmyadmin)
3. Create a new database named `b2b`
4. No username/password required (using default XAMPP settings)

### 2. Configuration

Update the following settings in `project/settings.py`:

```python
# RapidAPI Configuration
RAPIDAPI_KEY = 'your-actual-rapidapi-key-here'

# USSD Payment Configuration
USD_TO_SLSH_RATE = 8500  # Exchange rate: 1 USD = 8,500 SLSH
ZAAD_MERCHANT_CODE = '4008657'  # Telesom ZAAD merchant code
EDAHAB_MERCHANT_CODE = '4008657'  # Somtel eDahab merchant code
```

### 3. Python Dependencies

The project requires the following packages (already installed):
- Django 5.2.14
- mysqlclient 2.2.8
- requests (for API calls)

If you need to reinstall dependencies:
```bash
pip install django mysqlclient requests
```

### 4. Run Migrations

After creating the database, run the following commands to set up the database schema:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Run the Development Server

Start the Django development server:

```bash
python manage.py runserver
```

The application will be available at: http://127.0.0.1:8000

## Available Pages

- **Home Page** (`/`) - Product Discovery Dashboard
- **Product Detail** (`/product/`) - Individual product sourcing page
- **Logistics** (`/logistics/`) - Shipments tracking and wallet management
- **Checkout** (`/checkout/`) - Order review and payment processing with USSD

## Backend Features

### Database Models

- **ProductCache**: Standardizes 1688 and Pinduoduo product data
- **ProductVariant**: Tracks product options (sizes, colors, stock)
- **PriceTier**: Wholesale bracket ranges for bulk pricing
- **Order**: Tracks billing, USSD strings, and order status

### RapidAPI Integration

- **1688 Image Sourcing**: Fetches matching factory products from image URLs
- **Pinduoduo Batch Fetcher**: Retrieves product data in batches using goods IDs

### USSD Payment System

- **Dynamic Exchange Rate**: Real-time USD to SLSH conversion
- **ZAAD Automation**: Generates Telesom USSD strings (`*880*4008657*[AMOUNT]#`)
- **eDahab Automation**: Generates Somtel USSD strings (`*712*4008657*[AMOUNT]#`)
- **Real-time Recalculation**: Updates USSD strings when order totals change

### API Endpoints

- `POST /api/calculate-ussd/` - Dynamically recalculate USSD strings
- `POST /api/process-order/` - Process order and save to database

## Design System

The project uses a custom design system with:
- TailwindCSS for styling
- Material Symbols for icons
- Custom color palette with light/dark mode support
- Responsive design with mobile-first approach

## Database Configuration

The project is configured to use MySQL with the following settings:
- Database name: `b2b`
- Host: `localhost`
- Port: `3306`
- User: (empty - default XAMPP)
- Password: (empty - default XAMPP)

Configuration is in `project/settings.py` under the `DATABASES` setting.

## Project Structure

```
B2B/
├── core/                 # Main application
│   ├── models.py        # Database models
│   ├── views.py         # View functions & USSD logic
│   ├── services.py      # RapidAPI integrations
│   ├── urls.py          # URL routing
│   └── migrations/      # Database migrations
├── project/             # Django project settings
│   ├── settings.py      # Configuration
│   ├── urls.py          # Main URL configuration
│   └── ...
├── templates/           # HTML templates
│   ├── index.html       # Home page
│   ├── product_detail.html
│   ├── logistics.html
│   └── checkout.html    # USSD payment integration
├── static/              # Static files
├── manage.py            # Django management script
└── README.md            # This file
```

## Usage Examples

### Using the 1688 Image Sourcing API

```python
from core.services import fetch_1688_image_sourcing

products = fetch_1688_image_sourcing('https://example.com/product-image.jpg')
```

### Using the Pinduoduo Batch Fetcher

```python
from core.services import fetch_pinduoduo_batch_items

products = fetch_pinduoduo_batch_items('goods_id1,goods_id2,goods_id3')
```

### USSD String Generation

The checkout page automatically generates USSD strings based on:
- Selected payment method (ZAAD or eDahab)
- Current order total in SLSH
- Configured merchant codes

The generated strings are displayed in the payment section and can be triggered via mobile dial links.

## Next Steps

Tell me what functionality you'd like to add next, such as:
- User authentication and authorization
- Admin panel configuration
- Additional payment methods
- Order tracking system
- Email notifications
- Product search and filtering
