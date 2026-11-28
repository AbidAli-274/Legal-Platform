from attorneys.models import AttorneyContainer, AttorneyPage


def test_container_hash_is_filled_and_stable(firm):
    page = AttorneyPage.objects.create(firm=firm, attorney_page="https://acme.example/people")
    first = AttorneyContainer.objects.create(firm=firm, attorney_page=page, html_snippet="<div>Jane</div>")
    second = AttorneyContainer.objects.create(firm=firm, attorney_page=page, html_snippet="<div>  Jane </div>")
    assert first.html_snippet_hash == second.html_snippet_hash != ""


def test_container_str_prefers_extracted_name(firm):
    container = AttorneyContainer.objects.create(
        firm=firm, html_snippet="<div>x</div>", extracted_name="Jane Doe"
    )
    assert str(container) == "Jane Doe"
