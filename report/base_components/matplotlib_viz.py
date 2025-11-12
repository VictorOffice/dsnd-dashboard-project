from .base_component import BaseComponent

import matplotlib.pyplot
from fasthtml.common import Img
import matplotlib.pylab as plt
import matplotlib
import io
import base64

# This is necessary to prevent matplotlib from causing memory leaks
# https://stackoverflow.com/questions/31156578/matplotlib-doesnt-release-memory-after-savefig-and-close
matplotlib.use('Agg')
matplotlib.rcParams['savefig.transparent'] = True
matplotlib.rcParams['savefig.format'] = 'png'


def matplotlib2fasthtml(func):
    '''
    Copy of https://github.com/koaning/fh-matplotlib, which is currently hardcoding the 
    image format as jpg. png or svg is needed here.
    '''
    def wrapper(*args, **kwargs):
        # Reset the figure to prevent accumulation. Maybe we need a setting for this?
        fig = plt.figure()

        # Run function as normal
        func(*args, **kwargs)

        # Store it as base64 and put it into an image.
        my_stringIObytes = io.BytesIO()
        plt.savefig(my_stringIObytes)
        my_stringIObytes.seek(0)
        my_base64_jpgData = base64.b64encode(my_stringIObytes.read()).decode()

        # Close the figure to prevent memory leaks
        plt.close(fig)
        plt.close('all')
        return Img(src=f'data:image/jpg;base64, {my_base64_jpgData}')
    return wrapper


class MatplotlibViz(BaseComponent):

    @matplotlib2fasthtml
    def build_component(self, entity_id, model):
        return self.visualization(entity_id, model)
    
    def visualization(self, entity_id, model):
        pass

    # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    #  ESTA FUNCIÓN **DENTRO** DE LA CLASE MatplotlibViz (OJO INDENTACIÓN)
    # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def set_axis_styling(
        self,
        ax,
        *,
        # nombres “oficiales”
        spine_color=None,
        text_color=None,
        # alias compatibles con llamadas existentes
        border_color=None,
        font_color=None,
        spine_width: float = 1.0,
        grid: bool = False,
        tick_params: dict | None = None,
        **_
    ):
        # Resolver alias
        if spine_color is None and border_color is not None:
            spine_color = border_color
        if text_color is None and font_color is not None:
            text_color = font_color

        # Colores de título y etiquetas de ejes
        if text_color is not None:
            if ax.title: ax.title.set_color(text_color)
            if ax.xaxis and ax.xaxis.label: ax.xaxis.label.set_color(text_color)
            if ax.yaxis and ax.yaxis.label: ax.yaxis.label.set_color(text_color)

        # Ticks
        ax.tick_params(
            color=(spine_color if spine_color is not None else None),
            labelcolor=(text_color if text_color is not None else None)
        )

        # Bordes (spines)
        if spine_color is not None:
            for sp in ax.spines.values():
                sp.set_edgecolor(spine_color)
                sp.set_linewidth(spine_width)

        # Opcional: grid suave
        if grid:
            ax.grid(True, alpha=0.2)

        # tick_params extra del usuario
        if tick_params:
            ax.tick_params(**tick_params)

        # Estilo por defecto de líneas existentes (mantener tu comportamiento actual)
        for line in ax.get_lines():
            line.set_linewidth(4)
            line.set_linestyle('dashdot')
