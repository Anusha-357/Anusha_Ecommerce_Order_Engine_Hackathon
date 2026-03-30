# Django E-Commerce Simulation

This project is a modular, production-grade E-Commerce backend simulation built using Django. It demonstrates core backend engineering concepts, ensuring data integrity, transaction safety, and structural organization.

## Key Concepts Demonstrated

- **Service-Oriented Architecture (SOA):** Core business logic is decoupled from Django views and models. Functionality is organized into dedicated service modules (`product_service`, `cart_service`, `order_service`, `payment_service`, `inventory_service`).
- **Data Integrity & Transactions:** The checkout process is wrapped in atomic database transactions. If any step fails (e.g., payment failure or fraud detection), the entire transaction rolls back cleanly, ensuring no orphaned data.
- **Concurrency & Row-Level Locking:** Prevents race conditions during high-volume operations. The project includes a concurrency simulation that tests placing simultaneous orders on low-stock items.
- **Simulated Engines:** Contains pluggable failure engines (`failure_engine`, `fraud_engine`) to dynamically inject random or deterministic failures (e.g., `PaymentFailedException`, `FraudDetectedException`).
- **Event-Driven Logging:** Uses an application-level `Log` model to track state changes, errors, and system events.

## Project Structure

```
ecommerce_sim/
├── ecommerce_sim/         # Django project settings (settings, urls, wsgi, asgi)
├── sim/
│   ├── core/              # Core utilities or base logic
│   ├── engines/           # Fraud and Failure engines for simulating real-world issues
│   ├── services/          # Business logic services (Cart, Inventory, Order, Payment)
│   ├── migrations/        # Database migrations
│   ├── models.py          # Database models (Product, User, Cart, Order, Log, etc.)
│   ├── views.py           # User interface controllers
│   ├── templates/         # HTML templates for simulation UI
│   └── urls.py            # App-level routing
├── manage.py              # Django management script
└── db.sqlite3             # Default SQLite database
```

## Getting Started

### Prerequisites
- Python 3.8+
- Django 4.2+ 
*(Dependencies are likely listed in your environment, else install Django via `pip install django`)*

### Running the Application

1. **Apply Migrations**
   ```bash
   python manage.py migrate
   ```

2. **Start the Development Server**
   ```bash
   python manage.py runserver
   ```
   The application will be accessible at `http://127.0.0.1:8000/`.

### Testing Concurrency 

You can run the concurrency simulation via the UI or by visiting `/simulate-concurrency/`. This kicks off 5 parallel threads that attempt to checkout a single product with a stock of 3. You can review the logs after execution to see how the system handles the inventory constraint.

## Managing Simulated Failures

You can dynamically toggle the "Payment Failure Engine" from the UI or via the `/toggle-failure/` route. When enabled, all checkout attempts will simulate a mock gateway failure, demonstrating how the system catches the error, logs it securely, and safely rolls back the database without leaving an empty order or deducted inventory.
