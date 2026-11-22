stockflow/
├── manage.py
├── pyproject.toml
├── docker-compose.yml
├── .env.example
├── README.md
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── wsgi.py
│   ├── urls.py
│   ├── celery.py
│   └── settings/
│       ├── __init__.py
│       ├── base.py
│       ├── development.py
│       ├── production.py
│       └── components/
│           ├── apps.py
│           ├── auth.py
│           ├── database.py
│           ├── middleware.py
│           ├── cache.py
│           ├── celery.py
│           ├── drf.py
│           ├── docs.py
│           ├── logging.py
│           └── security.py
├── apps/
│   ├── common/
│   ├── accounts/
│   ├── tenants/
│   ├── catalog/
│   ├── warehouses/
│   ├── inventory/
│   ├── suppliers/
│   ├── procurement/
│   ├── sales/
│   └── reporting/
├── tests/
│   ├── conftest.py
│   ├── factories/
│   └── integration/
└── scripts/
