// Simulation types matching backend schemas

export type Strategy = 'stay' | 'switch' | 'random' | 'custom'
export type HostMode = 'fair_standard' | 'biased_open' | 'forgetful_host'

export interface SimulationConfig {
  trials: number
  seed: number
  strategy: Strategy
  hostMode: HostMode
  hostBiasP: number
  customSwitchProb: number
  sampleRate: number
  batchSize: number
}

export interface ConfidenceInterval {
  low: number
  high: number
}

export interface SimulationSummary {
  trials: number
  wins: number
  losses: number
  win_rate: number
  ci: ConfidenceInterval
}

export interface ConvergencePoint {
  n: number
  win_rate: number
}

export interface TrialSample {
  trial: number
  car_door: number
  player_pick: number
  host_opened: number
  switched: boolean
  won: boolean
}

export interface SimulationMeta {
  strategy: string
  host_mode: string
  seed: number
  host_bias_p: number | null
}

export interface SimulationResponse {
  summary: SimulationSummary
  convergence: ConvergencePoint[]
  sample: TrialSample[]
  meta: SimulationMeta
}

// ML Types
export interface MLMetrics {
  accuracy: number
  log_loss: number
  roc_auc: number | null
}

export interface MLCoefficients {
  intercept: number
  switch_coef: number
}

export interface WinProbabilities {
  p_win_stay: number
  p_win_switch: number
}

export interface MLTrainResponse {
  metrics: MLMetrics
  coef: MLCoefficients
  predicted_win_probabilities: WinProbabilities
  notes: string
  host_bias_estimate: number | null
}

export interface MLConfig {
  trials: number
  seed: number
  hostMode: HostMode
  hostBiasP: number
  testSplit: number
  inferHostBias: boolean
}
