# StockFlow

**Inventory & Business Operations Management System**

StockFlow is a business management platform designed to help businesses manage inventory, warehouse operations, suppliers, procurement, sales and operational reporting through a centralized system.

The platform is being developed with a modular architecture, making it easier to maintain, extend and integrate additional business capabilities as the product grows.

## Project Status

StockFlow is currently under active development.

Features and modules are being implemented progressively. Not all planned functionality is available yet.

## Technology Stack

### Backend

- Python
- Django
- Django REST Framework
- PostgreSQL
- Redis
- Celery

### Frontend

- React
- JavaScript / TypeScript
- Vite

### Supporting Technologies

- JWT Authentication
- API Documentation
- Automated Testing
- Git and GitHub

## Core Modules

The planned application architecture includes:

| Module | Responsibility |
| --- | --- |
| Accounts | User accounts, authentication, authorization and account security |
| Catalog | Products, categories, units and product information |
| Inventory | Stock quantities, movements and inventory tracking |
| Warehouse | Warehouse management and stock locations |
| Suppliers | Supplier records and management |
| Procurement | Purchasing and procurement workflows |
| Sales | Sales operations and transaction management |
| Reporting | Business and inventory reports |
| Common | Shared application functionality |

## Architecture

StockFlow follows a modular Django backend architecture with a separate React frontend.

```text
StockFlow/
│
├── apps/
│   ├── accounts/
│   ├── catalog/
│   ├── inventory/
│   ├── warehouse/
│   ├── suppliers/
│   ├── procurement/
│   ├── sales/
│   ├── reporting/
│   └── common/
│
├── config/
│   └── settings/
│
├── frontend/
├── logs/
├── media/
├── static/
├── .env
├── .gitignore
├── requirements.txt
├── README.md
└── LICENCE
```

## Development Setup

### 1. Clone the repository

```bash
git clone https://github.com/DazlahDjango/StockFlow.git
cd StockFlow
```

Access requires authorization to the private repository.

### 2. Create a Python virtual environment

Windows PowerShell:

```powershell
py -m venv flow
.\flow\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Copy `.env.example` to `.env` and replace its local placeholders. Never commit
the resulting `.env` file or real credentials.

Configure the required settings, including:

- Django secret key
- Database credentials
- PostgreSQL connection
- Redis connection
- Celery configuration
- Allowed hosts
- CORS settings

Never commit actual secrets or production credentials.

### 5. Run database migrations

```powershell
py manage.py migrate
```

### 6. Start the Django development server

```powershell
py manage.py runserver
```

### Frontend Setup

```powershell
npm --prefix frontend ci
npm --prefix frontend run dev
```

The development server is normally available at `http://localhost:5173`.

### Tests and checks

Backend tests use the configured PostgreSQL database and create a test database:

```powershell
pytest
python manage.py check
```

Frontend tests and production build:

```powershell
npm --prefix frontend test
npm --prefix frontend run build
```

## Project guidance

- [Contributing](./CONTRIBUTING.md)
- [Code of Conduct](./CODE_OF_CONDUCT.md)
- [Security Policy](./SECURITY.md)
- [Licence](./LICENCE)

## Development Principles

StockFlow is being developed with the following principles:

- Modular and maintainable architecture.
- Separation of business logic from API presentation.
- Secure authentication and authorization.
- Reliable database operations.
- Scalable application design.
- Reusable components and services.
- Automated testing and quality assurance.
- Maintainable documentation.

## Security

Security is an important consideration throughout development.

- Never commit `.env` files or credentials.
- Use strong secret keys and database passwords.
- Keep dependencies updated.
- Apply appropriate authentication and authorization controls.
- Configure production security settings before deployment.

For security-related concerns, contact the repository owner privately.

## Project Ownership and Licence

StockFlow is proprietary software.

All source code, architecture, documentation, designs and associated project materials are protected by the applicable intellectual property laws.

Use, copying, modification, redistribution, publication or commercial exploitation is prohibited unless expressly authorized in writing by the copyright owner.

See the `LICENCE` file for the applicable terms.

## Disclaimer

StockFlow is under active development. Features, architecture and implementation details may change as development progresses.

---

**StockFlow — Inventory & Business Operations Management System**

Proprietary Software. All Rights Reserved.
