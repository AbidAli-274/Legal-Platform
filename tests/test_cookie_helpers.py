from unittest import mock

from services.cookies import cookie_accept


class FakeElement:
    def __init__(self, text="Accept all"):
        self.text = text
        self.clicked = False

    def is_displayed(self):
        return not self.clicked

    def click(self):
        self.clicked = True


def test_saved_selector_with_unknown_type_does_nothing():
    driver = mock.Mock()
    assert cookie_accept.try_saved_cookie_selector(driver, "acme.example", "nope", "#x") == (
        False,
        None,
        None,
        None,
        False,
    )


def test_saved_selector_clicks_and_reports_banner_removed():
    element = FakeElement()
    driver = mock.Mock()
    driver.find_elements.side_effect = lambda by, value: [element]
    with mock.patch.object(cookie_accept.time, "sleep"):
        clicked, kind, value, text, removed = cookie_accept.try_saved_cookie_selector(
            driver, "acme.example", "css", "#accept"
        )
    assert clicked and removed
    assert (kind, value, text) == ("css", "#accept", "Accept all")


def test_handle_banner_returns_not_clicked_when_nothing_matches():
    driver = mock.Mock()
    driver.find_elements.return_value = []
    assert cookie_accept.handle_cookie_banner(driver, "acme.example")[0] is False
