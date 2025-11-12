# ============================================================
# combined_component.py
# ------------------------------------------------------------
# Defines the CombinedComponent base class.
# This class serves as a structural "engine" that assembles
# multiple child components (BaseComponents or FastHTML objects)
# into a single HTML layout container.
#
# Each dashboard section (such as the full Report) extends this
# class to combine smaller components into one unified element.
# ============================================================

from fastcore.xml import FT
from fasthtml.common import Div


class CombinedComponent:
    """
    A base class for combining multiple BaseComponent objects
    (or direct FastHTML elements) into one HTML division.
    """

    # Default container type for combined components
    # Can be overridden by subclasses (e.g., Div(cls="grid"))
    outer_div_type = Div(cls='container')

    # --------------------------------------------------------
    # Main callable method
    # --------------------------------------------------------
    def __call__(self, userid, model):
        """
        Executes all child components and returns them wrapped
        inside a single outer HTML div.
        """
        # Build and render each child component
        called_children = self.call_children(userid, model)

        # Define optional div attributes (e.g., CSS class, style)
        div_args = self.div_args(userid, model)

        # Return the fully assembled HTML container
        return self.outer_div(called_children, div_args)

    # --------------------------------------------------------
    # Helper: calls and renders all children
    # --------------------------------------------------------
    def call_children(self, userid, model):
        """
        Iterates through all children listed in the `children` attribute.
        Each child can be either:
          - a FastHTML object (FT)
          - or a subclass of BaseComponent
        """
        called = []
        for child in self.children:
            # If the child is a direct FastHTML element, call it with no args
            if isinstance(child, FT):
                called.append(child())
            else:
                # Otherwise, pass the user ID and model (Employee or Team)
                called.append(child(userid, model))

        # Return the list of rendered child components
        return called

    # --------------------------------------------------------
    # Optional method to define HTML arguments for outer div
    # --------------------------------------------------------
    def div_args(self, userid, model):
        """
        Returns additional arguments for the outer div, such as
        CSS classes or styles. Can be overridden by subclasses.
        """
        return {}

    # --------------------------------------------------------
    # Wraps children components inside the outer HTML container
    # --------------------------------------------------------
    def outer_div(self, children, div_args):
        """
        Builds and returns the final FastHTML div containing all children.
        The `outer_div_type` defines what type of HTML container is used.
        """
        # Reset children before re-rendering to prevent duplication
        self.outer_div_type.children = ()

        # Return the container populated with children and attributes
        return self.outer_div_type(*children, **div_args)

    