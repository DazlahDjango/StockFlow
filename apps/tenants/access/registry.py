from django.db import models


class TenantScopedRegistry:
    _models: dict = {}

    @classmethod
    def register(cls, model, *, field="tenant"):
        if not issubclass(model, models.Model):
            raise TypeError("Only Django models can be registered as tenant-scoped.")
        cls._models[model._meta.label_lower] = {"model": model, "field": field}

    @classmethod
    def unregister(cls, model):
        cls._models.pop(model._meta.label_lower, None)

    @classmethod
    def get(cls, model):
        return cls._models.get(model._meta.label_lower)

    @classmethod
    def all(cls):
        return dict(cls._models)

    @classmethod
    def clear(cls):
        cls._models.clear()


def register_tenant_scoped_model(model, *, field="tenant"):
    TenantScopedRegistry.register(model, field=field)
    return model


def tenant_scoped_models():
    return TenantScopedRegistry.all()