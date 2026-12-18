"""Checks every plugin should pass; add the tests of your own code below."""

from epiframe.plugins.testing import MakePlugin, MakeTile, check_plugin


def test_plugin(make_plugin: MakePlugin, make_tile: MakeTile) -> None:
    # set the entries your plugin needs to be valid, e.g. make_plugin(api_key="x")
    check_plugin(make_plugin(), make_tile)


# Examples (ePiframe 2.4+):
#
# def test_postprocess(make_plugin: MakePlugin, make_photo: MakePhoto) -> None:
#     photo = make_photo("hdmi")  # or "epaper", "gray"; vertical=True
#     make_plugin(position="1").postprocess_photo(photo)
#     with Image.open(photo.path) as image:
#         assert image.size == (1024, 600)
#
# def test_problem(make_plugin: MakePlugin, requests_mock) -> None:
#     requests_mock.get(API_URL, status_code=500)
#     plugin = make_plugin()
#     plugin.refresh(MagicMock())
#     assert ProblemStore().problems()[plugin.folder].problem.startswith("...")
