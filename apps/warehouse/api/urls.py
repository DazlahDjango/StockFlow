from django.urls import path

from apps.warehouse.api.views import AssignmentViewSet, CapacityViewSet, LocationViewSet, SettingsView, WarehouseViewSet


warehouse_list = WarehouseViewSet.as_view({"get": "list", "post": "create"})
warehouse_detail = WarehouseViewSet.as_view({"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"})
warehouse_activate = WarehouseViewSet.as_view({"post": "activate"})
warehouse_deactivate = WarehouseViewSet.as_view({"post": "deactivate"})
warehouse_suspend = WarehouseViewSet.as_view({"post": "suspend"})
warehouse_resume = WarehouseViewSet.as_view({"post": "resume"})
warehouse_archive = WarehouseViewSet.as_view({"post": "archive"})
warehouse_restore = WarehouseViewSet.as_view({"post": "restore"})
warehouse_set_default = WarehouseViewSet.as_view({"post": "set_default"})
warehouse_unset_default = WarehouseViewSet.as_view({"post": "unset_default"})

location_list = LocationViewSet.as_view({"get": "list", "post": "create"})
location_detail = LocationViewSet.as_view({"get": "retrieve", "put": "update", "patch": "partial_update", "delete": "destroy"})
location_tree = LocationViewSet.as_view({"get": "tree"})
location_defaults = LocationViewSet.as_view({"get": "defaults"})
location_move = LocationViewSet.as_view({"post": "move"})
location_archive = LocationViewSet.as_view({"post": "archive"})
location_restore = LocationViewSet.as_view({"post": "restore"})
location_set_default = LocationViewSet.as_view({"post": "set_default"})

assignment_list = AssignmentViewSet.as_view({"get": "list", "post": "create"})
assignment_detail = AssignmentViewSet.as_view({"get": "retrieve", "delete": "destroy"})
assignment_bulk = AssignmentViewSet.as_view({"post": "bulk_assign"})
assignment_update_role = AssignmentViewSet.as_view({"post": "update_role"})
assignment_set_primary = AssignmentViewSet.as_view({"post": "set_primary"})
assignment_suspend = AssignmentViewSet.as_view({"post": "suspend"})
assignment_resume = AssignmentViewSet.as_view({"post": "resume"})
assignment_revoke = AssignmentViewSet.as_view({"post": "revoke"})

capacity_list = CapacityViewSet.as_view({"get": "list", "post": "create"})
capacity_detail = CapacityViewSet.as_view({"get": "retrieve", "delete": "destroy"})
capacity_update_limit = CapacityViewSet.as_view({"post": "update_limit"})
capacity_enable = CapacityViewSet.as_view({"post": "enable"})
capacity_disable = CapacityViewSet.as_view({"post": "disable"})
capacity_reserve = CapacityViewSet.as_view({"post": "reserve"})
capacity_release = CapacityViewSet.as_view({"post": "release"})
capacity_utilization = CapacityViewSet.as_view({"get": "utilization"})


urlpatterns = [
    path("warehouses/", warehouse_list, name="warehouse-list"),
    path("warehouses/<str:pk>/", warehouse_detail, name="warehouse-detail"),
    path("warehouses/<int:pk>/activate/", warehouse_activate, name="warehouse-activate"),
    path("warehouses/<int:pk>/deactivate/", warehouse_deactivate, name="warehouse-deactivate"),
    path("warehouses/<int:pk>/suspend/", warehouse_suspend, name="warehouse-suspend"),
    path("warehouses/<int:pk>/resume/", warehouse_resume, name="warehouse-resume"),
    path("warehouses/<int:pk>/archive/", warehouse_archive, name="warehouse-archive"),
    path("warehouses/<int:pk>/restore/", warehouse_restore, name="warehouse-restore"),
    path("warehouses/<int:pk>/set-default/", warehouse_set_default, name="warehouse-set-default"),
    path("warehouses/<int:pk>/unset-default/", warehouse_unset_default, name="warehouse-unset-default"),

    path("warehouses/<int:warehouse_id>/locations/", location_list, name="location-list"),
    path("warehouses/<int:warehouse_id>/locations/<int:pk>/", location_detail, name="location-detail"),
    path("warehouses/<int:warehouse_id>/locations/tree/", location_tree, name="location-tree"),
    path("warehouses/<int:warehouse_id>/locations/defaults/", location_defaults, name="location-defaults"),
    path("warehouses/<int:warehouse_id>/locations/<int:pk>/move/", location_move, name="location-move"),
    path("warehouses/<int:warehouse_id>/locations/<int:pk>/archive/", location_archive, name="location-archive"),
    path("warehouses/<int:warehouse_id>/locations/<int:pk>/restore/", location_restore, name="location-restore"),
    path("warehouses/<int:warehouse_id>/locations/<int:pk>/set-default/", location_set_default, name="location-set-default"),

    path("warehouses/<int:warehouse_id>/assignments/", assignment_list, name="assignment-list"),
    path("warehouses/<int:warehouse_id>/assignments/<int:pk>/", assignment_detail, name="assignment-detail"),
    path("warehouses/<int:warehouse_id>/assignments/bulk-assign/", assignment_bulk, name="assignment-bulk-assign"),
    path("warehouses/<int:warehouse_id>/assignments/<int:pk>/update-role/", assignment_update_role, name="assignment-update-role"),
    path("warehouses/<int:warehouse_id>/assignments/<int:pk>/set-primary/", assignment_set_primary, name="assignment-set-primary"),
    path("warehouses/<int:warehouse_id>/assignments/<int:pk>/suspend/", assignment_suspend, name="assignment-suspend"),
    path("warehouses/<int:warehouse_id>/assignments/<int:pk>/resume/", assignment_resume, name="assignment-resume"),
    path("warehouses/<int:warehouse_id>/assignments/<int:pk>/revoke/", assignment_revoke, name="assignment-revoke"),

    path("warehouses/<int:warehouse_id>/capacities/", capacity_list, name="capacity-list"),
    path("warehouses/<int:warehouse_id>/capacities/<int:pk>/", capacity_detail, name="capacity-detail"),
    path("warehouses/<int:warehouse_id>/capacities/<int:pk>/update-limit/", capacity_update_limit, name="capacity-update-limit"),
    path("warehouses/<int:warehouse_id>/capacities/<int:pk>/enable/", capacity_enable, name="capacity-enable"),
    path("warehouses/<int:warehouse_id>/capacities/<int:pk>/disable/", capacity_disable, name="capacity-disable"),
    path("warehouses/<int:warehouse_id>/capacities/<int:pk>/reserve/", capacity_reserve, name="capacity-reserve"),
    path("warehouses/<int:warehouse_id>/capacities/<int:pk>/release/", capacity_release, name="capacity-release"),
    path("warehouses/<int:warehouse_id>/capacities/utilization/", capacity_utilization, name="capacity-utilization"),

    path("warehouses/<int:warehouse_id>/settings/", SettingsView.as_view(), name="warehouse-settings"),
    path("warehouses/<int:warehouse_id>/settings/reset/", __import__("apps.warehouse.api.views.settings", fromlist=["SettingsResetView"]).SettingsResetView.as_view(), name="warehouse-settings-reset"),
]