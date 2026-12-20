from types import SimpleNamespace

import script


class FakeSteer:
    def __init__(self, model, tokenizer):
        self.model = model
        self.tokenizer = tokenizer
        self.vectors = []
        self.reset_called = False

    def add(self, layer_idx: int, coeff: float, text: str):
        self.vectors.append({"layer_idx": layer_idx, "coeff": coeff, "text": text})

    def get_all(self):
        return list(self.vectors)

    def reset_all(self):
        self.vectors.clear()
        self.reset_called = True


class _DummyContext:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _DummyComponent:
    def __init__(self, *args, **kwargs):
        self.clicks = []

    def click(self, fn, inputs=None, outputs=None):
        self.clicks.append((fn, inputs, outputs))


def test_extension_metadata_and_setup(monkeypatch):
    fake_shared = SimpleNamespace(model=None, tokenizer=None)
    monkeypatch.setattr(script, "shared", fake_shared)
    assert script.params["display_name"] == "LLM Steer"
    assert script.params["is_tab"] is True

    script.setup()
    assert fake_shared.steered_model is None


def test_add_get_reset_and_model_reload(monkeypatch):
    model_v1 = object()
    model_v2 = object()
    fake_shared = SimpleNamespace(model=model_v1, tokenizer=object(), steered_model=None)
    monkeypatch.setattr(script, "shared", fake_shared)
    monkeypatch.setattr(script, "Steer", FakeSteer)

    msg = script.add_steering_vector(20, 0.4, "logical")
    assert "Layer 20" in msg
    assert "logical" in script.get_steering_vectors()

    # Switching models in oobabooga should create a fresh Steer wrapper
    fake_shared.model = model_v2
    script.add_steering_vector(12, -0.5, "concise")
    assert fake_shared.steered_model.model is model_v2
    assert len(fake_shared.steered_model.get_all()) == 1

    reset_msg = script.reset_steering_vectors()
    assert "reset" in reset_msg.lower()
    assert fake_shared.steered_model is None
    assert script.get_steering_vectors() == "No steering vectors found."


def test_validation_and_missing_model(monkeypatch):
    fake_shared = SimpleNamespace(model=None, tokenizer=None, steered_model=None)
    monkeypatch.setattr(script, "shared", fake_shared)
    monkeypatch.setattr(script, "Steer", FakeSteer)

    assert "No model loaded" in script.add_steering_vector(10, 0.5, "calm")
    assert "Error" in script.add_steering_vector(-1, 0.5, "calm")
    assert "Error" in script.add_steering_vector(10, 0.5, "   ")


def test_ui_wiring_without_live_gradio(monkeypatch):
    buttons = []

    def make_button(*args, **kwargs):
        btn = _DummyComponent(*args, **kwargs)
        buttons.append(btn)
        return btn

    fake_gr = SimpleNamespace(
        Row=lambda: _DummyContext(),
        Column=lambda: _DummyContext(),
        Number=_DummyComponent,
        Textbox=_DummyComponent,
        Button=make_button,
    )
    monkeypatch.setattr(script, "gr", fake_gr)
    script.ui()
    assert len(buttons) == 3
    assert all(len(btn.clicks) == 1 for btn in buttons)
