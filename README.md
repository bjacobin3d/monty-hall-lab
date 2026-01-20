# 🚪 Monty Hall Lab

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white)
![Vue.js](https://img.shields.io/badge/Vue.js-3-4FC08D?logo=vuedotjs&logoColor=white)
![Nuxt](https://img.shields.io/badge/Nuxt-3-00DC82?logo=nuxtdotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind-3-06B6D4?logo=tailwindcss&logoColor=white)

Interactive Monty Hall problem simulation with statistical analysis and ML.

## Screenshots

<p align="center">
  <img src="docs/screenshots/1.png" width="45%" alt="Playground Interface" />
  <img src="docs/screenshots/2.png" width="45%" alt="Simulation Results" />
</p>
<p align="center">
  <em>Playground: Configure strategies and run simulations with real-time convergence plots</em>
</p>

<p align="center">
  <img src="docs/screenshots/3.png" width="45%" alt="Trial Grid" />
  <img src="docs/screenshots/4.png" width="45%" alt="ML Lens" />
</p>
<p align="center">
  <em>Trial Grid visualization &amp; ML Lens: Train a model to discover the switching advantage</em>
</p>

## Features

**Playground**
- Run up to 2M trials with configurable strategies (Stay, Switch, Random, Custom)
- Deterministic seeds for reproducibility
- Convergence visualization with ECharts
- Trial Grid: visual win/loss pattern with streak stats
- CSV export

**Statistical Analysis**
- Wilson score 95% confidence intervals
- Compare multiple runs side-by-side
- Real-time convergence plots

**ML Component**
- Logistic regression learns switching advantage from data
- Optional host bias inference
- No rules encoded—pure empirical discovery

**Host Variants**
- **Standard**: Classic rules, 2/3 switch advantage
- **Biased**: Detectable preference patterns
- **Forgetful**: No knowledge = no advantage

## Quick Start

### Prerequisites

- Node.js 20+ (`.nvmrc` included)
- Python 3.12+
- pnpm: `npm install -g pnpm`
- uv: `pip install uv`

### Setup

```bash
git clone <your-repo-url>
cd monty-hall-lab

# Install dependencies
make install
```

### Development

```bash
# Start both services with hot reload
make dev

# Or separately:
make dev-backend   # http://localhost:8000
make dev-frontend  # http://localhost:3000
```

## API

### `GET /api/health`
Health check.

### `POST /api/simulate`
```json
{
  "trials": 10000,
  "seed": 42,
  "strategy": "switch",
  "host_mode": "fair_standard",
  "sample_rate": 0.1
}
```

### `POST /api/ml/train`
```json
{
  "trials": 10000,
  "seed": 42,
  "host_mode": "fair_standard",
  "infer_host_bias": false
}
```

## Testing

```bash
make test
make lint
make format
```

## Architecture

```text
monty-hall-lab/
├── backend/              # FastAPI + Python 3.12
│   ├── src/app/
│   │   ├── api/          # Routes
│   │   ├── core/         # Simulation, stats, ML
│   │   └── models/       # Pydantic schemas
│   └── tests/
└── frontend/             # Nuxt 3 + Vue 3 + TypeScript
    ├── components/       # Vue components
    ├── composables/      # State management
    └── utils/            # Shared utilities
```

### Stack

**Backend**: FastAPI, Uvicorn, Pydantic v2, NumPy, scikit-learn, pytest, ruff

**Frontend**: Nuxt 3, Vue 3, TypeScript, TailwindCSS, Nuxt UI, ECharts

## Host Variants

| Variant | Host Knows | May Reveal Car | Switch Wins | Optimal |
|---------|------------|----------------|-------------|---------|
| Standard | ✓ | ✗ | ~67% | Switch |
| Biased | ✓ | ✗ | ~67% | Switch |
| Forgetful | ✗ | ✓ | ~50% | Either |

## ML Lens

The model discovers the switching advantage from data:

1. Generate balanced data (half stay, half switch)
2. Train logistic regression: `P(win) = σ(β₀ + β₁ × switched)`
3. Positive β₁ → switching helps
4. Converges to P(win|stay) ≈ 0.33, P(win|switch) ≈ 0.67
