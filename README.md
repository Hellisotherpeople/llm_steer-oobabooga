# llm_steer-oobabooga
Steer LLM outputs toward (or away from) specific topics, styles, or behaviors using activation engineering / steering vectors inside the [oobabooga text-generation-webui](https://github.com/oobabooga/text-generation-webui).

Built on [`llm_steer`](https://github.com/Mihaiii/llm_steer) by [@Mihaiii](https://github.com/Mihaiii).

> **Note:** This extension only works with models loaded using the **Transformers** backend.

## Installation

### Option 1: Install from the oobabooga Session tab (recommended)
1. Install `llm_steer` into your `text-generation-webui` Python environment (e.g., `installer_files/env/bin/pip` or `uv pip install llm_steer`):
   ```bash
   /path/to/text-generation-webui/installer_files/env/bin/pip install llm_steer
   ```
2. Open `text-generation-webui`, go to the **Session** tab, paste `https://github.com/Hellisotherpeople/llm_steer-oobabooga` into **Install or update an extension**, press Enter, and enable `llm_steer-oobabooga`.

   ![Screenshot from 2024-03-20 16-29-03.png](https://raw.githubusercontent.com/Hellisotherpeople/llm_steer-oobabooga/main/Screenshot%20from%202024-03-20%2016-29-03.png)

### Option 2: Manual clone
```bash
cd /path/to/text-generation-webui/extensions
git clone https://github.com/Hellisotherpeople/llm_steer-oobabooga
pip install -r llm_steer-oobabooga/requirements.txt
```
Then restart `text-generation-webui` with `--extensions llm_steer-oobabooga` (or toggle it in the **Session** tab).

## Usage

Load a model with the **Transformers** loader, then open the **LLM Steer** tab:

* **Layer Index (`int`)**: Transformer layer to inject the steering vector into. Earlier/middle layers are typically more general; Mistral-7B models have 32 layers (layer ~16–24 is a good starting point).
* **Coefficient (`float`)**: Steering strength. Supports negative values for fast negative steering.
* **Steering Text (`str`)**: Concept or prompt used to construct the activation vector.

Click **Add Steering Vector** to stack one or more vectors, **Get Steering Vectors** to inspect active vectors, and **Reset Steering Vectors** to clear all hooks.

## Local Development & Tests

```bash
uv run pytest
```

## Why Activation Steering?

1. Consumes zero context-window / system-prompt tokens.
2. Fine-grained continuous control over concept intensity across any combination of layers.
3. Negative coefficients provide fast negative steering without full classifier-free guidance overhead.
4. Simple building block for personalization, style control, and alignment experiments.

Further reading:
1. [Activation Addition: Steering Language Models Without Optimization](https://arxiv.org/abs/2308.10248)
2. [Steering GPT-2-XL by adding an activation vector](https://www.greaterwrong.com/posts/5spBue2z2tw4JuDCx/steering-gpt-2-xl-by-adding-an-activation-vector)

Related projects:
1. [repeng / control vectors](https://github.com/vgel/repeng)
2. [Prompt Fusion (for automatic1111)](https://github.com/ljleb/prompt-fusion-extension)

## Screenshots
(No vector)

![image](https://github.com/Hellisotherpeople/llm_steer-oobabooga/assets/12686966/3c24d58d-aae1-4d55-8560-09a6c294afb2)

(Add Sad Vector)

![image](https://github.com/Hellisotherpeople/llm_steer-oobabooga/assets/12686966/e7d4d331-e7b2-4390-8e21-a8fa3d97672c)

![image](https://github.com/Hellisotherpeople/llm_steer-oobabooga/assets/12686966/375da759-e059-4168-bec2-d1b25dd9f476)

(Add Tax Preparation Vector)

![image](https://github.com/Hellisotherpeople/llm_steer-oobabooga/assets/12686966/0af98f35-23ed-414a-a1e8-96b8ea0b783b)

![image](https://github.com/Hellisotherpeople/llm_steer-oobabooga/assets/12686966/0d18e73b-8e2c-44c7-8f39-d33f8f154fed)
