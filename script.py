"""oobabooga text-generation-webui extension for activation steering via llm_steer.

Adds a dedicated "LLM Steer" tab to apply, inspect, and reset layer-level
steering vectors on models loaded with the Transformers backend.
"""

from __future__ import annotations

from typing import Any

try:
    import gradio as gr
except ImportError:  # pragma: no cover - allows offline testing without Gradio
    gr = None  # type: ignore[assignment]

try:
    from llm_steer import Steer
except ImportError:  # pragma: no cover - allows offline testing without llm_steer
    Steer = None  # type: ignore[assignment]

try:
    from modules import shared
except ImportError:  # pragma: no cover - allows importing outside text-generation-webui
    shared = None  # type: ignore[assignment]


params = {
    "display_name": "LLM Steer",
    "is_tab": True,
}


def setup() -> None:
    """Executed once when text-generation-webui imports the extension."""
    if shared is not None:
        shared.steered_model = None


def _ensure_steered_model() -> tuple[Any | None, str | None]:
    """Return an active ``Steer`` wrapper bound to the currently loaded model."""
    if shared is None:
        return None, "oobabooga shared runtime state is unavailable."
    if Steer is None:
        return None, "llm_steer is not installed. Run: pip install llm_steer"
    if getattr(shared, "model", None) is None or getattr(shared, "tokenizer", None) is None:
        return None, "No model loaded. Load a model with the Transformers loader first."

    steered = getattr(shared, "steered_model", None)
    if steered is None or getattr(steered, "model", None) is not shared.model:
        steered = Steer(shared.model, shared.tokenizer)
        shared.steered_model = steered
    return steered, None


def add_steering_vector(layer_idx: Any, coeff: Any, text: str) -> str:
    """Add a steering vector to the active Transformers model."""
    if layer_idx is None:
        return "Error: Layer Index is required."
    if coeff is None:
        return "Error: Coefficient is required."

    try:
        parsed_layer = int(layer_idx)
        parsed_coeff = float(coeff)
    except (TypeError, ValueError) as exc:
        return f"Error: invalid numeric input ({exc})."

    if parsed_layer < 0:
        return "Error: Layer Index must be non-negative."
    if not text or not str(text).strip():
        return "Error: Steering Text must be non-empty."

    steered, err = _ensure_steered_model()
    if err is not None or steered is None:
        return err or "Unable to initialize steering wrapper."

    steered.add(layer_idx=parsed_layer, coeff=parsed_coeff, text=str(text))
    shared.model = steered.model
    return (
        f"Steering vector added: Layer {parsed_layer}, "
        f"Coefficient {parsed_coeff}, Text '{text}'"
    )


def reset_steering_vectors() -> str:
    """Remove all active steering vectors and detach the wrapper."""
    if shared is None:
        return "oobabooga shared runtime state is unavailable."
    steered = getattr(shared, "steered_model", None)
    if steered is not None:
        steered.reset_all()
        shared.steered_model = None
        return "All steering vectors reset."
    return "No active steering vectors to reset."


def get_steering_vectors() -> str:
    """Format currently active steering vectors for display in the UI."""
    if shared is None:
        return "oobabooga shared runtime state is unavailable."
    steered = getattr(shared, "steered_model", None)
    if steered is not None:
        vectors = steered.get_all()
        return str(vectors) if vectors else "No steering vectors found."
    return "No steering vectors found."


def ui() -> None:
    """Build the Gradio UI tab inside text-generation-webui."""
    if gr is None:
        raise RuntimeError("gradio is required to render the LLM Steer UI.")

    with gr.Row():
        with gr.Column():
            layer_idx = gr.Number(label="Layer Index", value=20, precision=0)
            coeff = gr.Number(label="Coefficient", value=0.4)
            text = gr.Textbox(label="Steering Text", value="logical")
            add_button = gr.Button("Add Steering Vector")
            add_output = gr.Textbox(label="Add Status", interactive=False)
        with gr.Column():
            reset_button = gr.Button("Reset Steering Vectors")
            get_button = gr.Button("Get Steering Vectors")
            steering_vectors_output = gr.Textbox(label="Steering Vectors", interactive=False)

    add_button.click(
        add_steering_vector,
        inputs=[layer_idx, coeff, text],
        outputs=[add_output],
    )
    reset_button.click(
        reset_steering_vectors,
        outputs=[steering_vectors_output],
    )
    get_button.click(
        get_steering_vectors,
        outputs=[steering_vectors_output],
    )
