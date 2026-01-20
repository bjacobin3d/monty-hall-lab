import type {
  SimulationConfig,
  SimulationResponse,
  MLConfig,
  MLTrainResponse,
} from '~/types/simulation'

interface SimulationState {
  config: SimulationConfig
  result: SimulationResponse | null
  loading: boolean
  error: string | null
  history: SimulationResponse[]
}

interface MLState {
  config: MLConfig
  result: MLTrainResponse | null
  loading: boolean
  error: string | null
}

const defaultSimulationConfig: SimulationConfig = {
  trials: 10000,
  seed: 42,
  strategy: 'switch',
  hostMode: 'fair_standard',
  hostBiasP: 0.5,
  customSwitchProb: 0.5,
  sampleRate: 0.1,
  batchSize: 500,
}

const defaultMLConfig: MLConfig = {
  trials: 10000,
  seed: 42,
  hostMode: 'fair_standard',
  hostBiasP: 0.5,
  testSplit: 0.2,
  inferHostBias: false,
}

export const useSimulation = () => {
  // Simulation state
  const simulationState = useState<SimulationState>('simulation', () => ({
    config: { ...defaultSimulationConfig },
    result: null,
    loading: false,
    error: null,
    history: [],
  }))

  // ML state
  const mlState = useState<MLState>('ml', () => ({
    config: { ...defaultMLConfig },
    result: null,
    loading: false,
    error: null,
  }))

  // Run simulation
  const runSimulation = async (config?: Partial<SimulationConfig>) => {
    const state = simulationState.value

    // Merge with current config
    if (config) {
      state.config = { ...state.config, ...config }
    }

    state.loading = true
    state.error = null

    try {
      const response = await $fetch<SimulationResponse>('/api/simulate', {
        method: 'POST',
        body: {
          trials: state.config.trials,
          seed: state.config.seed,
          strategy: state.config.strategy,
          host_mode: state.config.hostMode,
          host_bias_p: state.config.hostBiasP,
          custom_switch_prob: state.config.customSwitchProb,
          sample_rate: state.config.sampleRate,
          batch_size: state.config.batchSize,
        },
      })

      state.result = response

      // Add to history (keep last 5)
      state.history = [response, ...state.history].slice(0, 5)
    } catch (err) {
      state.error = err instanceof Error ? err.message : 'Simulation failed'
    } finally {
      state.loading = false
    }
  }

  // Run ML training
  const trainModel = async (config?: Partial<MLConfig>) => {
    const state = mlState.value

    // Merge with current config
    if (config) {
      state.config = { ...state.config, ...config }
    }

    state.loading = true
    state.error = null

    try {
      const response = await $fetch<MLTrainResponse>('/api/ml/train', {
        method: 'POST',
        body: {
          trials: state.config.trials,
          seed: state.config.seed,
          host_mode: state.config.hostMode,
          host_bias_p: state.config.hostBiasP,
          test_split: state.config.testSplit,
          infer_host_bias: state.config.inferHostBias,
        },
      })

      state.result = response
    } catch (err) {
      state.error = err instanceof Error ? err.message : 'Training failed'
    } finally {
      state.loading = false
    }
  }

  // Download CSV
  const downloadCSV = async () => {
    const state = simulationState.value

    try {
      const response = await fetch('/api/simulate?format=csv', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          trials: state.config.trials,
          seed: state.config.seed,
          strategy: state.config.strategy,
          host_mode: state.config.hostMode,
          host_bias_p: state.config.hostBiasP,
          custom_switch_prob: state.config.customSwitchProb,
        }),
      })

      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'monty_hall_simulation.csv'
      a.click()
      URL.revokeObjectURL(url)
    } catch (err) {
      console.error('CSV download failed:', err)
    }
  }

  // Update config without running
  const updateConfig = (config: Partial<SimulationConfig>) => {
    simulationState.value.config = { ...simulationState.value.config, ...config }
  }

  const updateMLConfig = (config: Partial<MLConfig>) => {
    mlState.value.config = { ...mlState.value.config, ...config }
  }

  // Reset to defaults
  const resetConfig = () => {
    simulationState.value.config = { ...defaultSimulationConfig }
  }

  const resetMLConfig = () => {
    mlState.value.config = { ...defaultMLConfig }
  }

  // Clear results
  const clearResults = () => {
    simulationState.value.result = null
    simulationState.value.history = []
    simulationState.value.error = null
  }

  return {
    // Simulation
    simulationConfig: computed(() => simulationState.value.config),
    simulationResult: computed(() => simulationState.value.result),
    simulationLoading: computed(() => simulationState.value.loading),
    simulationError: computed(() => simulationState.value.error),
    simulationHistory: computed(() => simulationState.value.history),
    runSimulation,
    updateConfig,
    resetConfig,
    clearResults,
    downloadCSV,

    // ML
    mlConfig: computed(() => mlState.value.config),
    mlResult: computed(() => mlState.value.result),
    mlLoading: computed(() => mlState.value.loading),
    mlError: computed(() => mlState.value.error),
    trainModel,
    updateMLConfig,
    resetMLConfig,
  }
}
