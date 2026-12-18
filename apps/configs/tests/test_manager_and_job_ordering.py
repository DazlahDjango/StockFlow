from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import patch

from django.apps import apps
from django.test import SimpleTestCase
from django.utils import timezone

from apps.configs.managers.base import PlatformManagerBase
from apps.configs.models.jobs import PlatformJob
from apps.configs.services.database.migrations import list_pending_migrations


class StandaloneManagerBindingTests(SimpleTestCase):
    def test_concrete_managers_bind_to_their_models(self) -> None:
        for model in apps.get_app_config("configs").get_models():
            manager_class = model._default_manager.__class__
            if not issubclass(manager_class, PlatformManagerBase):
                continue

            manager = manager_class()
            with self.subTest(manager=manager_class.__name__):
                self.assertIs(manager.model, model)
                self.assertIs(manager.get_queryset().model, model)


class JobQueueOrderingTests(SimpleTestCase):
    def test_worker_queryset_excludes_future_jobs_and_orders_highest_priority_first(self) -> None:
        query = str(PlatformJob.objects.ordered_for_worker().query).upper()

        self.assertIn("SCHEDULED_AT", query)
        self.assertIn("IS NULL", query)
        self.assertIn("PRIORITY_RANK", query)
        self.assertIn("DESC", query)

    def test_due_jobs_include_unscheduled_jobs(self) -> None:
        query = str(PlatformJob.objects.due(moment=timezone.now()).query).upper()

        self.assertIn("SCHEDULED_AT", query)
        self.assertIn("IS NULL", query)


class TargetedMigrationPlanTests(SimpleTestCase):
    @patch("apps.configs.services.database.migrations.MigrationExecutor")
    def test_pending_plan_uses_target_app_leaves_and_preserves_dependencies(self, executor_class) -> None:
        dependency = SimpleNamespace(app_label="dependency_app", name="0001_initial")
        target = SimpleNamespace(app_label="target_app", name="0002_update")
        executor = executor_class.return_value
        executor.loader.graph.leaf_nodes.return_value = [("target_app", "0002_update"), ("unrelated_app", "0001_initial")]
        executor.migration_plan.return_value = [(dependency, False), (target, False)]

        pending = list_pending_migrations(target_app="target_app")

        self.assertEqual(pending, [
            {"app": "dependency_app", "name": "0001_initial", "backwards": False},
            {"app": "target_app", "name": "0002_update", "backwards": False},
        ])
        executor.migration_plan.assert_called_once_with([("target_app", "0002_update")])
