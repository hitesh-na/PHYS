# Force Diagram Generator v8 — Architecture Refactor

v8 fixes the main problem from earlier versions: the model was generating messy drawing coordinates.

## New pipeline

```text
student prompt
→ semantic physics planner
→ layout engine
→ clean textbook renderer
→ image
```

## Why this is better

Earlier versions used:

```text
prompt → HF JSON scene graph with raw coordinates → renderer
```

That caused overlapping labels and ugly diagrams.

v8 uses:

```text
prompt → physics intent only → controlled layout templates
```

So the LLM can understand the prompt, but the renderer owns diagram quality.

## Files

- `physics_planner.py` — parses prompt into semantic physics intent
- `layout_engine.py` — chooses single/two/three-panel layout
- `renderer.py` — clean textbook rendering templates
- `diagram_schema.py` — Pydantic schemas
- `app.py` — Streamlit UI
- `cli.py` — command-line runner

## Install

```powershell
cd V:\force_diagram_generator_v8_arch_refactor
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If activation is blocked:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

## Optional Hugging Face setup

Create `.env`:

```powershell
notepad .env
```

Add:

```text
HF_TOKEN=your_real_token_here
HF_MODEL=openai/gpt-oss-120b
HF_PROVIDER=fireworks-ai
```

## Run app

```powershell
python -m streamlit run app.py
```

## CLI examples

```powershell
python cli.py "draw a clean textbook pendulum force diagram with 30 degrees and components" --show-intent --output pendulum.png
python cli.py "rough incline block with friction and mg sin theta mg cos theta components" --output incline.png
python cli.py "incline pulley system with hanging mass, friction, tension and components" --output incline_pulley.png
python cli.py "spring block force diagram with normal force gravity and spring force" --output spring.png
python cli.py "atwood machine with two hanging masses and tension" --output atwood.png
```

## Important design rule

HF should not create raw arrow coordinates anymore.

HF should only create semantic intent, like:

```json
{
  "scenario": "pendulum",
  "angle_deg": 30,
  "show_components": true,
  "layout": "two_panel"
}
```

The layout engine and renderer create the final clean image.


## v8.1 update

Added:
- Dedicated rope/tension-pull handling for block-on-table prompts.
- If prompt mentions rope/string/cable/tension, the horizontal pull is labeled `T`.
- Fixed Streamlit deprecation warning by using `width="stretch"` instead of `use_container_width=True`.

Test prompt:

```text
draw a clean textbook force diagram of a block on a rough horizontal surface pulled to the right by a rope with tension T, showing normal force N upward, weight mg downward, friction f to the left, and tension T to the right
```
