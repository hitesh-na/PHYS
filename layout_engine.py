from __future__ import annotations

from diagram_schema import DiagramIntent


def choose_layout(intent: DiagramIntent) -> DiagramIntent:
    """
    Layout decision layer.

    v8 keeps this separate so future improvements can happen here:
    - split crowded diagrams into multiple panels
    - add automatic label-spacing rules
    - choose scene/FBD/component views
    - reject bad layouts before rendering
    """
    intent = intent.model_copy(deep=True)

    if intent.layout == "auto":
        if intent.scenario in {"incline_pulley", "atwood_machine"}:
            intent.layout = "three_panel"
        elif intent.show_components or intent.mode in {"components", "detailed"}:
            intent.layout = "two_panel"
        else:
            intent.layout = "single_panel"

    # Force textbook detailed diagrams into readable split layouts.
    if intent.scenario == "pendulum" and (intent.show_components or intent.mode in {"components", "detailed"}):
        intent.layout = "two_panel"

    if intent.scenario == "incline_block" and (intent.show_components or intent.show_friction):
        intent.layout = "two_panel"

    if intent.scenario == "incline_pulley":
        intent.layout = "three_panel"

    intent.notes.append(f"Layout engine selected {intent.layout}.")
    return intent
