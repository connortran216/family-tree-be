import importlib
import pkgutil


def import_view_modules(views_package_name: str) -> None:
    """Import all modules under a package to trigger router registration."""
    package = importlib.import_module(views_package_name)
    for module_info in pkgutil.walk_packages(package.__path__, f"{views_package_name}."):
        importlib.import_module(module_info.name)

