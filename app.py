from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from physics_planner import parse_intent
from layout_engine import choose_layout
from renderer import render_intent


load_dotenv()

st.set_page_config(page_title="Force Diagram Generator v8", layout="wide")

st.title("📘 Force Diagram Generator v8")
st.caption("Prompt → semantic physics intent → layout engine → clean textbook renderer")

prompt = st.text_area(
    "Student prompt",
    value="draw a clean textbook pendulum force diagram showing tension, weight, mg sin theta, mg cos theta components, and an angle of 30 degrees",
    height=90,
)

col1, col2 = st.columns([1, 1])

with col1:
    planner = st.selectbox(
        "Planner",
        ["rule", "hf"],
        index=0,
        help="v8 uses HF only for semantic intent, not raw coordinates. This keeps diagrams clean.",
    )

with col2:
    allow_fallback = st.checkbox("Allow fallback to rule planner", value=True)

with st.expander("Hugging Face semantic planner settings", expanded=False):
    hf_model = st.text_input("HF model", value="openai/gpt-oss-120b")
    hf_provider = st.text_input("HF provider", value="fireworks-ai")
    st.caption("HF now chooses scenario/options only. The layout engine and renderer still control final image quality.")

if st.button("Generate clean diagram", type="primary"):
    if not prompt.strip():
        st.error("Enter a prompt first.")
    else:
        try:
            with st.spinner("Planning and rendering..."):
                intent, used_planner = parse_intent(
                    prompt,
                    planner=planner,
                    model=hf_model,
                    provider=hf_provider,
                    allow_fallback=allow_fallback,
                )
                intent = choose_layout(intent)

                with tempfile.TemporaryDirectory() as tmp:
                    out = Path(tmp) / "force_diagram_v8.png"
                    render_intent(intent, str(out))

                    st.subheader("Generated diagram")
                    st.image(str(out), width="stretch")

                    with st.expander("Detected semantic physics intent", expanded=False):
                        st.json(intent.model_dump())
                        st.write(f"Planner used: `{used_planner}`")

                    st.download_button(
                        "Download PNG",
                        data=out.read_bytes(),
                        file_name="force_diagram_v8.png",
                        mime="image/png",
                    )
                    st.download_button(
                        "Download intent JSON",
                        data=intent.model_dump_json(indent=2).encode("utf-8"),
                        file_name="diagram_intent_v8.json",
                        mime="application/json",
                    )
        except Exception as exc:
            st.exception(exc)
