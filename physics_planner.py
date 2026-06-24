from __future__ import annotations

import json
import os
import re
from typing import Optional

from dotenv import load_dotenv
from pydantic import ValidationError

from diagram_schema import DiagramIntent


def _contains_any(text: str, words: list[str]) -> bool:
    return any(w in text for w in words)


def extract_angle_degrees(prompt: str, default: float = 30.0) -> float:
    p = prompt.lower()
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:degrees|degree|deg|°)", p)
    if m:
        value = float(m.group(1))
        if 0 <= value <= 85:
            return value
    return default


def rule_parse_intent(prompt: str) -> DiagramIntent:
    """
    Deterministic semantic parser.

    This is intentionally simple and safe. HF can improve semantic parsing later,
    but it should not directly produce final coordinates.
    """
    p = prompt.lower()
    angle = extract_angle_degrees(prompt, 30.0)

    mode = "auto"
    if _contains_any(p, ["component", "components", "decompose", "decomposition", "sin", "cos"]):
        mode = "components"
    if _contains_any(p, ["free body", "free-body", "fbd"]):
        mode = "fbd"
    if _contains_any(p, ["detailed", "textbook", "clean", "full", "complete"]):
        mode = "detailed"

    show_components = mode in {"components", "detailed"} or _contains_any(p, ["sin", "cos", "component"])
    show_friction = _contains_any(p, ["friction", "rough", "mu", "μ"])
    show_applied = _contains_any(p, ["applied", "push", "pull", "pulled", "pulling", "external force", "force p", "force f", "rope"])
    pull_is_tension = _contains_any(p, ["tension", "rope", "string", "cable", "pulled by a rope", "pulling with a rope"])
    show_axes = not _contains_any(p, ["no axes", "without axes", "hide axes"])

    scenario = "generic_force_diagram"
    if "pendulum" in p:
        scenario = "pendulum"
    elif _contains_any(p, ["incline pulley", "pulley incline", "block on incline connected", "hanging mass"]) and "incline" in p:
        scenario = "incline_pulley"
    elif _contains_any(p, ["incline", "ramp", "slope", "inclined plane"]):
        scenario = "incline_block"
    elif _contains_any(p, ["spring", "hooke"]):
        scenario = "spring_block"
    elif _contains_any(p, ["atwood", "two masses over pulley", "two hanging masses"]):
        scenario = "atwood_machine"
    elif _contains_any(p, ["free fall", "falling", "dropped object"]):
        scenario = "free_fall"
    elif _contains_any(p, ["table", "horizontal surface", "flat surface", "block"]):
        scenario = "block_on_table"

    layout = "auto"
    if _contains_any(p, ["single panel", "one panel"]):
        layout = "single_panel"
    elif _contains_any(p, ["two panel", "two-panel", "separate", "split"]):
        layout = "two_panel"
    elif _contains_any(p, ["three panel", "three-panel"]):
        layout = "three_panel"

    return DiagramIntent(
        prompt=prompt,
        scenario=scenario,
        mode=mode,
        angle_deg=angle,
        show_components=show_components,
        show_axes=show_axes,
        show_friction=show_friction,
        show_applied_force=show_applied,
        pull_is_tension=pull_is_tension,
        layout=layout,
        notes=["Parsed by rule planner."],
    )


def _extract_json_object(text: str) -> dict:
    text = (text or "").strip()
    if not text:
        raise ValueError("HF returned empty content.")

    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    try:
        return json.loads(text)
    except Exception:
        pass

    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        return json.loads(text[start:end + 1])

    raise ValueError(f"Could not parse JSON from HF response: {text[:500]}")


def hf_parse_intent(prompt: str, model: str, provider: str) -> DiagramIntent:
    """
    HF only returns semantic intent, not final drawing coordinates.

    This is the core v8 fix. We do NOT trust model-generated coordinates for
    clean diagrams. The renderer owns layout quality.
    """
    load_dotenv()

    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("Missing openai package. Run: pip install -r requirements.txt") from exc

    token = os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACEHUB_API_TOKEN")
    if not token:
        raise RuntimeError("HF_TOKEN not found in .env or environment.")

    provider = (provider or "fireworks-ai").strip()
    model_id = model.strip()
    if ":" not in model_id and provider:
        model_id = f"{model_id}:{provider}"

    client = OpenAI(
        base_url="https://router.huggingface.co/v1",
        api_key=token,
    )

    schema = DiagramIntent.model_json_schema()
    system = f"""
You convert physics-diagram requests into a semantic intent JSON object.
Return ONLY valid JSON. No markdown. No explanation.

Do NOT create drawing coordinates.
Do NOT create arrows or shapes.
Only infer scenario, mode, angle, force options, and layout choice.

Allowed scenarios:
pendulum, incline_block, incline_pulley, spring_block, atwood_machine, block_on_table, free_fall, generic_force_diagram.

Schema:
{json.dumps(schema, indent=2)}
""".strip()

    response = client.chat.completions.create(
        model=model_id,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        temperature=0.0,
        max_tokens=1200,
    )

    content = response.choices[0].message.content
    data = _extract_json_object(content)
    data["prompt"] = prompt

    try:
        intent = DiagramIntent.model_validate(data)
    except ValidationError as exc:
        raise ValueError(f"HF returned invalid intent JSON: {exc}") from exc

    intent.notes.append(f"Parsed by HF semantic planner using {model_id}.")
    return intent


def parse_intent(
    prompt: str,
    planner: str = "rule",
    model: str = "openai/gpt-oss-120b",
    provider: str = "fireworks-ai",
    allow_fallback: bool = True,
) -> tuple[DiagramIntent, str]:
    if planner == "hf":
        try:
            return hf_parse_intent(prompt, model=model, provider=provider), "hf"
        except Exception as exc:
            print(f"[warning] HF semantic planner failed: {exc}")
            if not allow_fallback:
                raise
            intent = rule_parse_intent(prompt)
            intent.notes.append("HF failed; fell back to rule semantic parser.")
            return intent, "rule-fallback"

    return rule_parse_intent(prompt), "rule"
