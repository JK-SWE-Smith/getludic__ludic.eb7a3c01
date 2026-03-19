from abc import ABCMeta
from collections.abc import Iterator, Mapping, Sequence
from typing import Any, ClassVar

from .format import Template, format_attrs, format_element, process_template


class BaseElement(metaclass=ABCMeta):
    html_header: ClassVar[str | None] = None
    html_name: ClassVar[str | None] = None
    void_element: ClassVar[bool] = False
    template_wrap_in: ClassVar[type[BaseElement] | None] = None
    children: Sequence[Any]
    attrs: Mapping[str, Any]
    context: dict[str, Any]

    def __init__(self, *children: Any, **attrs: Any) -> None:
        """Initialize the element with children and attributes."""
        self.children = children
        self.attrs = dict(attrs)
        self.context = {}

    def __str__(self) -> str:
        """Return string representation of the element."""
        return self.to_string()

    def __bytes__(self) -> bytes:
        """Return bytes representation of the element."""
        return self.to_string().encode('utf-8')

    def __len__(self) -> int:
        """Return the number of children."""
        return len(self.children)

    def __iter__(self) -> Iterator[Any]:
        """Iterate over the children."""
        return iter(self.children)

    def __repr__(self) -> str:
        """Return a representation of the element."""
        return f"<{self.__class__.__name__} attrs={self.attrs!r}>"

    def __eq__(self, other: Any) -> bool:
        """Check equality with another element."""
        if not isinstance(other, BaseElement):
            return False
        return self.children == other.children and self.attrs == other.attrs

    def _format_attributes(self, is_html: bool = False) -> str:
        """Format the attributes as a string."""
        return format_attrs(self.attrs, is_html=is_html)

    def _format_children(self) -> str:
        """Format the children content as a string."""
        result = []
        for child in self.children:
            if isinstance(child, BaseElement):
                result.append(child.to_string())
            else:
                result.append(str(child))
        return ''.join(result)

    @property
    def aliased_attrs(self) -> dict[str, Any]:
        """Attributes as a dict with keys renamed to their aliases."""
        return dict(self.attrs)

    @property
    def text(self) -> str:
        """Get the text content of the element."""
        text_parts = []
        for child in self.children:
            if isinstance(child, str):
                text_parts.append(child)
            elif isinstance(child, BaseElement):
                text_parts.append(child.text)
        return ''.join(text_parts)

    def is_simple(self) -> bool:
        """Check if the element is simple (i.e. contains only one primitive type)."""
        if not self.children:
            return True
        if len(self.children) == 1:
            child = self.children[0]
            return isinstance(child, (str, int, float, bool, type(None)))
        return False

    def has_attributes(self) -> bool:
        """Check if the element has any attributes."""
        return bool(self.attrs)

    def to_string(self, pretty: bool = True, _level: int = 0) -> str:
        """Convert the element tree to a string representation.

        Args:
            pretty (bool, optional): Whether to indent the string. Defaults to True.

        Returns:
            str: The string representation of the element tree.
        """
        indent = "    " if pretty else ""
        current_indent = indent * _level
        next_indent = indent * (_level + 1)
        
        html_name = self.html_name or self.__class__.__name__
        
        # Format attributes
        attrs_str = self._format_attributes()
        attrs_part = f" {attrs_str}" if attrs_str else ""
        
        # Handle void elements
        if self.void_element:
            return f"{current_indent}<{html_name}{attrs_part}>"
        
        # Format children
        children_str = self._format_children()
        
        if pretty and children_str:
            # Multi-line format with children on separate lines
            lines = [f"{current_indent}<{html_name}{attrs_part}>"]
            for child in self.children:
                if isinstance(child, BaseElement):
                    lines.append(child.to_string(pretty=pretty, _level=_level + 1))
                else:
                    lines.append(f"{next_indent}{child}")
            lines.append(f"{current_indent}</{html_name}>")
            return '\n'.join(lines)
        else:
            # Single line format
            return f"{current_indent}<{html_name}{attrs_part}>{children_str}</{html_name}>"

    def to_html(self) -> str:
        """Convert an element tree to an HTML string."""
        html_name = self.html_name or self.__class__.__name__
        
        # Format attributes
        attrs_str = self._format_attributes(is_html=True)
        attrs_part = f" {attrs_str}" if attrs_str else ""
        
        # Handle void elements
        if self.void_element:
            return f"<{html_name}{attrs_part}>"
        
        # Format children
        children_str = self._format_children()
        
        return f"<{html_name}{attrs_part}>{children_str}</{html_name}>"
