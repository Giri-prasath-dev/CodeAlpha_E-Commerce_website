# Stelmart E-commerce Store

A simple e-commerce store built with Django, MySQL, and Bootstrap.

## Project Overview

- **Project Name**: Stelmart
- **Database**: MySQL
- **Backend**: Django 6.0
- **Frontend**: HTML, CSS, Bootstrap 5
- **Authentication**: Custom User model with email-based login

## Features

- User registration and authentication (email-based login)
- Product browsing with categories
- Shopping cart functionality
- Order placement and tracking
- User profile management

## Models

### CustomUser (accounts/models.py)

- email (unique, used for login)
- first_name
- last_name
- phone (optional)
- is_active
- is_staff
- date_joined

### Product (store/models.py)

- name
- slug (auto-generated)
- description
- price
- stock_quantity
- category (ForeignKey)
- image
- is_available
- created_at
- updated_at

### Order (store/models.py)

- order_number (auto-generated unique)
- user (ForeignKey to CustomUser)
- status (pending, processing, shipped, delivered, cancelled)
- total_amount
- shipping_address
- order_date
- created_at
- updated_at

### OrderItem (store/models.py)

- order (ForeignKey)
- product (ForeignKey)
- quantity
- price (price at time of order)
- created_at

### Category (store/models.py)

- name (unique)
- description
- created_at

## Setup Instructions

### 1. Prerequisites

- Python 3.8+
- MySQL Server
- pip

### 2. Install Dependencies

```
bash
pip install django mysqlclient crispy-forms
pip install pillow
```


### 3. Run Development Server

```
bash
python manage.py runserver
```

![Homepage](assets/stelmart1.png)

![ProductPage](assets/stelmart2.png)

## Thank You.
