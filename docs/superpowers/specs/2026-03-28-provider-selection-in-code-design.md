# Provider Selection In Code Design

## Context

The project now supports both Gemini and OpenRouter through Google ADK. The first implementation introduced provider selection through environment variables such as `LOGISTICS_AGENT_MODEL_PROVIDER` and provider-specific model variables.

That works mechanically, but it mixes two separate concerns:

- Secrets and credentials
- Application behavior and strategy

For this repository, the desired architecture is stricter:

- `.env` should contain secrets only
- Provider choice should be made in code
- The active provider should be obvious from a single configuration location

## Goal

Refactor provider selection so that:

1. `.env` and `.env.example` only contain `GOOGLE_API_KEY` and `OPENROUTER_API_KEY` as provider secrets.
2. The currently active provider is selected in code, not from environment variables.
3. The switch happens in a single configuration module, not scattered through agent code.
4. The rest of the application continues to consume a single `build_model()` interface.

## Recommended Approach

Use a single constant in [config.py](/Users/baichaowei/work/logistics-ai-agent/logistics_agent/config.py):

```python
ACTIVE_PROVIDER = "gemini"
```

Keep provider selection centralized in that file. `build_model()` should branch based on `ACTIVE_PROVIDER`, load the required API key from environment, and return the correct ADK model configuration.

This keeps the architecture clean:

- Environment variables provide credentials
- Code provides behavior
- Agent definitions remain provider-agnostic

## Design

### 1. Centralized Provider Switch

`logistics_agent/config.py` owns:

- `ACTIVE_PROVIDER`
- default model identifiers for Gemini and OpenRouter
- provider-specific builder helpers
- the public `build_model()` entry point

The file should remain small and explicit. No dynamic provider discovery is needed for this project.

### 2. Secrets-Only Environment

`.env.example` should be reduced to the secrets actually needed by supported providers:

```env
GOOGLE_API_KEY=your-gemini-api-key-here
# OPENROUTER_API_KEY=your-openrouter-api-key-here
```

The following should be removed from environment-driven configuration:

- `LOGISTICS_AGENT_MODEL_PROVIDER`
- `LOGISTICS_AGENT_GEMINI_MODEL`
- `LOGISTICS_AGENT_OPENROUTER_MODEL`

If model names need to change, they should change in code next to `ACTIVE_PROVIDER`.

Vertex AI is out of scope for this design. It should not appear in `.env.example`, README setup guidance, or validation rules after this refactor.

### 3. Stable Agent Interface

`agent.py` should continue to do only this:

```python
MODEL = build_model()
```

No provider logic should leak into the agent hierarchy. The coordinator and sub-agents should not need to know whether they are using Gemini or OpenRouter.

### 4. Validation Rules

Configuration behavior should be explicit:

- If `ACTIVE_PROVIDER == "gemini"` and `GOOGLE_API_KEY` is missing, fail with `Gemini provider requires GOOGLE_API_KEY`.
- If `ACTIVE_PROVIDER == "openrouter"` and `OPENROUTER_API_KEY` is missing, fail with `OpenRouter provider requires OPENROUTER_API_KEY`.
- If `ACTIVE_PROVIDER` is not supported, fail immediately with `Unsupported model provider: <name>`.

### 5. Documentation

README should explain provider switching like this:

- Put both API keys in `.env` if you want both available.
- Change `ACTIVE_PROVIDER` in `logistics_agent/config.py` to choose which one the app uses.

That wording matches the architecture and removes ambiguity.

## Alternatives Considered

### Alternative A: Keep Provider Selection In Environment Variables

This is flexible, but it makes runtime behavior less obvious and pushes strategy into deployment configuration. That is not the desired architecture for this project.

### Alternative B: Put Provider Selection Directly In `agent.py`

This is simpler short-term, but it spreads configuration responsibility into the agent definition file and makes future extension messier.

## Recommendation

Implement the single-constant approach in `config.py`.

It is the cleanest fit for the current codebase because:

- it preserves the existing configuration boundary
- it keeps agent code unchanged except for consuming `build_model()`
- it makes the active provider immediately visible to any reviewer
- it keeps `.env` limited to secrets

## Acceptance Criteria

The design is considered implemented when:

1. `config.py` contains a single code-level provider switch.
2. `.env.example` documents only `GOOGLE_API_KEY` and `OPENROUTER_API_KEY`.
3. `.env` no longer needs provider-selection variables to run correctly.
4. Tests validate provider selection based on code configuration, not environment-provider flags.
5. README tells users to switch provider in code, not through env flags.
