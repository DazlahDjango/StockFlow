apps/<domain>/
├── __init__.py
├── apps.py
├── admin.py
├── constants.py
├── validators.py
├── exceptions.py
├── utils.py
├── signals.py
├── models/
│   ├── __init__.py
│   ├── base.py            # abstract tenant-aware model
│   └── <entity>.py        # one file per aggregate root
├── managers/
│   ├── __init__.py
│   └── <entity>_manager.py
├── querysets/
│   ├── __init__.py
│   └── <entity>_queryset.py
├── services/
│   ├── __init__.py
│   ├── <operation>.py     # e.g. receive_purchase_order.py
│   └── selectors.py       # read-side queries (optional split)
├── api/
│   ├── __init__.py
│   ├── urls.py
│   ├── views/
│   │   ├── __init__.py
│   │   └── <entity>_views.py
│   ├── serializers/
│   │   ├── __init__.py
│   │   ├── <entity>_serializers.py
│   │   └── common.py
│   ├── permissions/
│   │   ├── __init__.py
│   │   └── <entity>_permissions.py
│   ├── filters/
│   │   ├── __init__.py
│   │   └── <entity>_filters.py
│   ├── pagination.py      # app-specific if it diverges from default
│   └── schema/
│       └── <entity>_schema.py
├── tasks/
│   ├── __init__.py
│   └── <task>.py
├── consumers/             # only if realtime is needed
│   └── __init__.py
├── migrations/
└── tests/
    ├── __init__.py
    ├── factories.py
    ├── test_models.py
    ├── test_managers.py
    ├── test_services/
    │   └── test_<operation>.py
    └── test_api/
        └── test_<entity>_views.py
