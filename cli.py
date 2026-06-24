from __future__ import annotations

import argparse
from pathlib import Path

from dotenv import load_dotenv

from physics_planner import parse_intent
from layout_engine import choose_layout
from renderer import render_intent


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Prompt-to-layout force diagram generator v8")
    parser.add_argument("prompt", help="Student prompt")
    parser.add_argument("--planner", choices=["rule", "hf"], default="rule")
    parser.add_argument("--model", default="openai/gpt-oss-120b")
    parser.add_argument("--provider", default="fireworks-ai")
    parser.add_argument("--output", default="diagram.png")
    parser.add_argument("--no-fallback", action="store_true")
    parser.add_argument("--show-intent", action="store_true")
    args = parser.parse_args()

    intent, used = parse_intent(
        args.prompt,
        planner=args.planner,
        model=args.model,
        provider=args.provider,
        allow_fallback=not args.no_fallback,
    )
    intent = choose_layout(intent)
    render_intent(intent, args.output)

    print(f"Saved: {Path(args.output).resolve()}")
    print(f"Planner used: {used}")
    if args.show_intent:
        print(intent.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
