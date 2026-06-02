import django_filters

from jobs.models import JobDetail


class JobDetailFilter(django_filters.FilterSet):
    """Filters for job details.

    By default only successfully analysed jobs are returned. Pass
    ``include_all_statuses=true`` to see failed and errored jobs as well.
    """

    firm_name = django_filters.CharFilter(field_name="firm__name", lookup_expr="icontains")
    firm_domain = django_filters.CharFilter(field_name="firm__domain", lookup_expr="icontains")
    job_title = django_filters.CharFilter(lookup_expr="icontains")
    practice_area = django_filters.CharFilter(lookup_expr="icontains")
    seniority_level = django_filters.CharFilter(lookup_expr="icontains")
    city = django_filters.CharFilter(lookup_expr="icontains")
    created_at_after = django_filters.DateFilter(field_name="created_at", lookup_expr="gte")
    created_at_before = django_filters.DateFilter(field_name="created_at", lookup_expr="lte")

    class Meta:
        model = JobDetail
        fields = ["firm", "status"]

    @property
    def qs(self):
        queryset = super().qs
        params = getattr(self.request, "query_params", {})
        include_all = str(params.get("include_all_statuses", "false")).lower() == "true"
        if not include_all and "status" not in params:
            queryset = queryset.filter(status__iexact="success")
        return queryset
