from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field


Scenario = Literal[
    "pendulum",
    "incline_block",
    "incline_pulley",
    "spring_block",
    "atwood_machine",
    "block_on_table",
    "free_fall",
    "generic_force_diagram",
]

DiagramMode = Literal["scene", "fbd", "components", "detailed", "auto"]


class DiagramIntent(BaseModel):
    """
    Semantic physics intent.

    Important v8 design choice:
    The LLM/HF model is allowed to choose this intent, but NOT raw drawing coordinates.
    Coordinates/layout are created by layout_engine.py and renderer.py so diagrams stay clean.
    """

    prompt: str = ""
    scenario: Scenario = "generic_force_diagram"
    mode: DiagramMode = "auto"

    angle_deg: float = Field(default=30.0, ge=0.0, le=85.0)
    show_components: bool = False
    show_axes: bool = True
    show_friction: bool = False
    show_tension: bool = True
    show_normal: bool = True
    show_weight: bool = True
    show_applied_force: bool = False
    pull_is_tension: bool = False

    # System parameters / names
    mass_label: str = "m"
    block_label: str = "m"
    hanging_mass_label: str = "m₂"
    incline_mass_label: str = "m₁"
    spring_label: str = "k"
    coefficient_label: Optional[str] = None

    # Layout choice
    layout: Literal["single_panel", "two_panel", "three_panel", "auto"] = "auto"
    textbook_style: bool = True

    notes: list[str] = Field(default_factory=list)


class RenderResult(BaseModel):
    output_path: str
    intent: DiagramIntent
    used_planner: str
