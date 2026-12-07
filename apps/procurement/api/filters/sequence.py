from django_filters import rest_framework as filters

from apps.procurement.constants import SequenceResetPolicy, SequenceScope
from apps.procurement.models import Sequence


class SequenceFilter(filters.FilterSet):
    scope = filters.MultipleChoiceFilter(choices=SequenceScope.choices)
    reset_policy = filters.MultipleChoiceFilter(choices=SequenceResetPolicy.choices)
    prefix = filters.CharFilter(lookup_expr="iexact")
    is_active = filters.BooleanFilter()
    search = filters.CharFilter(method="filter_search")
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = Sequence
        fields = ("scope", "reset_policy", "prefix", "is_active")

    def filter_search(self, queryset, name, value):
        return queryset.search(value)