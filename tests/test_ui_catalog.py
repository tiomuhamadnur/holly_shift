"""Design system catalog is reachable only while DEBUG is on (P0-T09)."""
import pytest


@pytest.mark.django_db
def test_ui_catalog_renders_in_debug(client, settings):
    settings.DEBUG = True

    response = client.get("/dev/ui/")

    assert response.status_code == 200
    assert "Design system catalog" in response.content.decode()
    assert "status-sedang" in response.content.decode()


@pytest.mark.django_db
def test_ui_catalog_hidden_when_debug_off(client, settings):
    settings.DEBUG = False

    response = client.get("/dev/ui/")

    assert response.status_code == 404


@pytest.mark.django_db
def test_ui_catalog_has_no_external_assets(client, settings):
    settings.DEBUG = True

    response = client.get("/dev/ui/")
    html = response.content.decode()

    # External hyperlinks (for example the developer LinkedIn footer) are allowed;
    # only externally loaded runtime assets are forbidden in the internal network.
    for asset_prefix in ('<script src="http', '<img src="http', '<source src="http'):
        assert asset_prefix not in html
    assert 'rel="stylesheet" href="http' not in html
    assert 'as="font" href="http' not in html
