# ============================================================
# dashboard.py
# ------------------------------------------------------------
# FastHTML dashboard for the Udacity "Data Science Dashboard" project.
# This file defines all frontend logic and routes required
# to visualize employee and team performance data and
# the model-predicted recruitment risk.
#
# Key Features:
# - Interactive filters (Employee / Team)
# - Line chart showing cumulative performance events
# - Bar chart showing predicted recruitment risk
# - Notes table listing recent manager feedback
# ============================================================

from fasthtml.common import FastHTML, Div, H1, P, serve
import matplotlib.pyplot as plt
import pandas as pd

# ------------------------------------------------------------
# Ensure relative imports work when running as a standalone script
# ------------------------------------------------------------
from pathlib import Path
import sys
THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

# ------------------------------------------------------------
# Import the installed package containing SQL logic
# ------------------------------------------------------------
from employee_events import Employee, Team

# ------------------------------------------------------------
# Local utility for loading the pre-trained model
# ------------------------------------------------------------
from utils import load_model

# ------------------------------------------------------------
# Base and combined FastHTML components
# ------------------------------------------------------------
from base_components.dropdown import Dropdown
from base_components.base_component import BaseComponent
from base_components.radio import Radio
from base_components.matplotlib_viz import MatplotlibViz
from base_components.data_table import DataTable

from combined_components.form_group import FormGroup
from combined_components.combined_component import CombinedComponent


# ============================================================
# Custom Dashboard Components
# ============================================================

class ReportDropdown(Dropdown):
    """Dropdown menu that dynamically updates based on the selected profile type."""
    def build_component(self, entity_id, model):
        # Label the selector based on model type (Employee or Team)
        self.label = model.name
        return super().build_component(entity_id, model)

    def component_data(self, entity_id, model):
        # Return pairs of IDs and names to populate dropdown options
        return model.names()


class Header(BaseComponent):
    """Dynamic title component displaying the entity type."""
    def build_component(self, entity_id, model):
        return H1(f"{model.name.title()} Performance")


class LineChart(MatplotlibViz):
    """Line chart showing cumulative positive/negative performance events over time."""
    def visualization(self, asset_id, model):
        # Fetch and clean event data
        df = model.event_counts(asset_id).fillna(0)

        # Validation: ensure the date column exists
        if "event_date" not in df.columns:
            raise ValueError("event_counts() must include 'event_date' column")

        # Aggregate cumulative values and rename columns
        df = df.set_index("event_date").sort_index()
        cum = df[["positive_events", "negative_events"]].cumsum()
        cum.columns = ["Positive", "Negative"]

        # Create and style matplotlib figure
        fig, ax = plt.subplots()
        cum.plot(ax=ax)
        self.set_axis_styling(ax, border_color="black", font_color="black")
        ax.set_title("Cumulative Performance Events (30d)")
        ax.set_xlabel("Date")
        ax.set_ylabel("Count")
        return fig


class BarChart(MatplotlibViz):
    """Bar chart visualizing predicted recruitment risk."""
    predictor = load_model()

    def visualization(self, asset_id, model):
        # Retrieve model input data
        X = model.model_data(asset_id)

        # Handle missing or empty data
        if X is None or (isinstance(X, pd.DataFrame) and X.empty):
            X = pd.DataFrame([{"positive_events": 0, "negative_events": 0}])

        # Predict recruitment risk
        p = self.predictor.predict_proba(X)[:, 1]
        pred = float(p.mean()) if getattr(model, "name", "") == "team" else float(p[0])

        # Build horizontal bar chart
        fig, ax = plt.subplots()
        ax.barh([""], [pred])
        ax.set_xlim(0, 1)
        ax.set_title("Predicted Recruitment Risk", fontsize=20)
        self.set_axis_styling(ax, border_color="black", font_color="black")
        return fig


class Visualizations(CombinedComponent):
    """Container that groups multiple visualization components."""
    children = [LineChart(), BarChart()]
    outer_div_type = Div(cls="grid")


class NotesTable(DataTable):
    """Displays manager notes associated with the employee/team."""
    def component_data(self, entity_id, model):
        df = model.notes(entity_id)
        if not isinstance(df, pd.DataFrame):
            df = pd.DataFrame(df, columns=["note_date", "note"])
        return df


class DashboardFilters(FormGroup):
    """Radio selector and dropdown filters to switch between Employee and Team views."""
    id = "top-filters"
    action = "/update_data"
    method = "POST"
    children = [
        Radio(values=["Employee", "Team"], name="profile_type",
              hx_get="/update_dropdown", hx_target="#selector"),
        ReportDropdown(id="selector", name="user-selection"),
    ]


class Report(CombinedComponent):
    """Defines the full dashboard layout by combining all components."""
    children = [Header(), DashboardFilters(), Visualizations(), NotesTable()]


# ============================================================
# FastHTML Application and Routes
# ============================================================

# Initialize the FastHTML app
app = FastHTML()
report = Report()

@app.get("/")
def index():
    """Default route — displays employee #1 performance view."""
    return report(1, Employee())

@app.get("/employee/{employee_id:int}")
def employee_page(employee_id: int):
    """Route displaying a specific employee’s dashboard."""
    return report(employee_id, Employee())

@app.get("/team/{team_id:int}")
def team_page(team_id: int):
    """Route displaying a specific team’s dashboard."""
    return report(team_id, Team())

@app.get("/update_dropdown{r}")
def update_dropdown(r):
    """Updates dropdown options when switching between Employee and Team filters."""
    dropdown = DashboardFilters.children[1]
    profile = r.query_params["profile_type"]
    return dropdown(None, Team() if profile == "Team" else Employee())

@app.post("/update_data")
async def update_data(r):
    """Redirects to the selected entity’s page when filter form is submitted."""
    from fasthtml.common import RedirectResponse
    data = await r.form()
    profile = data._dict["profile_type"]
    selection = data._dict["user-selection"]
    url = f"/team/{selection}" if profile == "Team" else f"/employee/{selection}"
    return RedirectResponse(url, status_code=303)


# ------------------------------------------------------------
# Entry point for local execution (useful for testing)
# ------------------------------------------------------------
if __name__ == "__main__":
    serve()
