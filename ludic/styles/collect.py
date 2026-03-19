from collections.abc import Mapping, MutableMapping
from typing import Any

from ludic.base import BaseElement

from .themes import Theme, get_default_theme
from .types import CSSProperties, GlobalStyles

GLOBAL_STYLES_CACHE: MutableMapping[str, GlobalStyles] = {}


def format_styles(styles: GlobalStyles, separator: str='\n') ->str:
    """Format styles from all registered elements.

    Args:
        styles (GlobalStyles): Styles to format.
    """
    def is_css_property(value: Any) -> bool:
        """Check if a value represents CSS properties (not nested styles)."""
        if not isinstance(value, Mapping):
            return False
        return all(not isinstance(v, Mapping) for v in value.values())

    def format_key(key: str | tuple[str, ...]) -> str:
        """Convert key to string format."""
        if isinstance(key, tuple):
            return " ".join(key)
        return key

    def format_properties(props: CSSProperties) -> str:
        """Format CSS properties into a string."""
        lines = []
        for prop, value in props.items():
            # Convert camelCase to kebab-case
            prop_kebab = "".join(
                f"-{c.lower()}" if c.isupper() else c for c in prop
            ).lstrip("-")
            lines.append(f"  {prop_kebab}: {value};")
        return "\n".join(lines)

    def format_rules(styles: GlobalStyles, parent: str = "") -> list[str]:
        """Recursively format style rules."""
        lines = []

        for key, value in styles.items():
            selector = format_key(key)

            if is_css_property(value):
                full_selector = f"{parent} {selector}".strip() if parent else selector
                lines.append(f"{full_selector} {{")
                lines.append(format_properties(value))
                lines.append("}")
            else:
                # Nested styles (descendant selectors)
                nested_selector = f"{parent} {selector}".strip() if parent else selector
                lines.extend(format_rules(value, nested_selector))

        return lines

    return separator.join(format_rules(styles))


def from_components(
    *components: type[BaseElement], theme: Theme | None = None
) -> GlobalStyles:
    """Global styles collector from given components.

    Example usage:

        class Page(Component[AnyChildren, NoAttrs]):

            @override
            def render(self) -> html:
                return html(
                    head(
                        title("An example Example"),
                        styles(collect_from_components()),
                    ),
                    body(
                        *self.children,
                    ),
                )

    This would render an HTML page containing the ``<style>`` element
    with the styles the given components.
    """
    theme = theme or get_default_theme()
    all_styles: dict[str | tuple[str, ...], CSSProperties | GlobalStyles] = {}

    for component in components:
        styles = getattr(component, "styles", {})

        if not isinstance(styles, Mapping):
            continue
        elif hasattr(styles, "context"):
            styles.context["theme"] = theme

        for key, value in styles.items():
            if isinstance(value, Mapping):
                all_styles[key] = value

    return all_styles


def from_loaded(cache: bool = False, theme: Theme | None = None) -> GlobalStyles:
    """Global styles collector from loaded components.

    Args:
        cache (bool): Whether to cache the result Default is False.

    Returns:
        GlobalStyles: Collected styles from loaded components.
    """
    from ludic.components import COMPONENT_REGISTRY

    global GLOBAL_STYLES_CACHE
    theme = theme or get_default_theme()

    if cache and GLOBAL_STYLES_CACHE.get(theme.name):
        return GLOBAL_STYLES_CACHE[theme.name]

    loaded = (
        element for elements in COMPONENT_REGISTRY.values() for element in elements
    )
    result = from_components(*loaded, theme=theme)
    if cache:
        GLOBAL_STYLES_CACHE[theme.name] = result
    return result
