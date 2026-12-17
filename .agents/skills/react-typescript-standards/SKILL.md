---
name: react-typescript-standards
description: >-
  Use this skill when building or reviewing React + TypeScript components,
  custom hooks, API clients, or ESLint/Vite configs in resilience-engine.
---

# React + TypeScript Production Standards

Applies to the React + TypeScript control plane (`frontend/`).

## TypeScript & Component Rules

- **Strict compiler settings**: `strict: true`, `noImplicitAny: true`, `noUncheckedIndexedAccess: true`, `noUnusedLocals: true`, `noUnusedParameters: true`. Never use `any` or suppress errors with `@ts-ignore`.
- **Component & Hook Separation (SRP)**:
  - Keep JSX components `<= 40` lines and focused on presentation.
  - Extract polling, fetching, and state transitions into custom hooks (`useChaosStatus`, `useExperimentStream`) using `AbortController` cleanup and explicit timeouts.
  - Keep all HTTP calls in `src/services/` with typed request/response schemas.
- **Security**: Never use `dangerouslySetInnerHTML`, `eval()`, `new Function()`, or unvalidated `href` schemes (`javascript:`).

## ESLint Baseline Config

When scaffolding `frontend/`, copy [eslint.config.mjs](./resources/eslint.config.mjs) (flat config) or enforce equivalent rules (`max-lines-per-function`, `max-params`, `complexity`, `max-depth`, `max-lines`, `@typescript-eslint/no-explicit-any`).

## Verification Commands

```bash
npx tsc --noEmit
npx eslint . --max-warnings 0
npm run build
python .agents/skills/sast-and-quality-gates/scripts/sast_metrics.py --path frontend/src
```
