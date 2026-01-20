<script setup lang="ts">
import { formatPercent, formatNumber } from '~/utils/format'

const { simulationResult, simulationConfig, simulationLoading } = useSimulation()

const theoreticalWinRate = computed(() => {
  const strategy = simulationConfig.value.strategy
  const hostMode = simulationConfig.value.hostMode

  if (hostMode === 'forgetful_host') {
    return strategy === 'switch' ? 0.5 : 0.5 // Varies based on filtering
  }

  switch (strategy) {
    case 'stay':
      return 1 / 3
    case 'switch':
      return 2 / 3
    case 'random':
      return 0.5
    case 'custom':
      const p = simulationConfig.value.customSwitchProb
      return (1 / 3) * (1 - p) + (2 / 3) * p
    default:
      return 0.5
  }
})

const strategyLabel = computed(() => {
  const labels: Record<string, string> = {
    stay: 'Always Stay',
    switch: 'Always Switch',
    random: 'Random (50/50)',
    custom: `Custom (${(simulationConfig.value.customSwitchProb * 100).toFixed(0)}% switch)`,
  }
  return labels[simulationConfig.value.strategy] || 'Unknown'
})
</script>

<template>
  <div class="bg-background-elevated border border-border rounded-2xl overflow-hidden">
    <!-- Header -->
    <div class="px-6 py-4 border-b border-border-subtle flex items-center justify-between">
      <h2 class="text-lg font-semibold text-white">Results Summary</h2>
      <UBadge v-if="simulationResult" color="emerald" variant="soft" size="sm">
        {{ strategyLabel }}
      </UBadge>
    </div>

    <!-- Loading State -->
    <div v-if="simulationLoading" class="p-12 flex items-center justify-center">
      <div class="flex flex-col items-center gap-4">
        <UIcon name="i-heroicons-arrow-path" class="w-8 h-8 text-accent-cyan animate-spin" />
        <p class="text-gray-400">Running simulation...</p>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else-if="!simulationResult" class="p-12 flex items-center justify-center">
      <div class="text-center">
        <div class="w-16 h-16 mx-auto mb-4 rounded-2xl bg-background-muted flex items-center justify-center">
          <span class="text-3xl">🎲</span>
        </div>
        <p class="text-gray-400 mb-2">No simulation results yet</p>
        <p class="text-sm text-gray-500">Configure your parameters and run a simulation</p>
      </div>
    </div>

    <!-- Results -->
    <div v-else class="p-6 space-y-6">
      <!-- Main Stats Grid -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <!-- Win Rate -->
        <div class="bg-background-muted rounded-xl p-4">
          <div class="text-sm text-gray-400 mb-1">Win Rate</div>
          <div class="text-2xl font-bold text-accent-cyan font-mono">
            {{ formatPercent(simulationResult.summary.win_rate, 2) }}
          </div>
          <div class="text-xs text-gray-500 mt-1">
            Expected: {{ formatPercent(theoreticalWinRate, 2) }}
          </div>
        </div>

        <!-- Wins -->
        <div class="bg-background-muted rounded-xl p-4">
          <div class="text-sm text-gray-400 mb-1">Wins</div>
          <div class="text-2xl font-bold text-accent-emerald font-mono">
            {{ formatNumber(simulationResult.summary.wins) }}
          </div>
        </div>

        <!-- Losses -->
        <div class="bg-background-muted rounded-xl p-4">
          <div class="text-sm text-gray-400 mb-1">Losses</div>
          <div class="text-2xl font-bold text-accent-rose font-mono">
            {{ formatNumber(simulationResult.summary.losses) }}
          </div>
        </div>

        <!-- Trials -->
        <div class="bg-background-muted rounded-xl p-4">
          <div class="text-sm text-gray-400 mb-1">Total Trials</div>
          <div class="text-2xl font-bold text-white font-mono">
            {{ formatNumber(simulationResult.summary.trials) }}
          </div>
        </div>
      </div>

      <!-- Confidence Interval -->
      <div class="bg-background-muted rounded-xl p-4">
        <div class="flex items-center justify-between mb-3">
          <span class="text-sm font-medium text-gray-300">95% Confidence Interval (Wilson)</span>
          <span class="text-xs text-gray-500">True win rate is likely within this range</span>
        </div>

        <!-- CI Visualization -->
        <div class="relative h-8 bg-background rounded-lg overflow-hidden">
          <!-- Full range background -->
          <div class="absolute inset-0 flex items-center px-2">
            <div class="w-full h-1 bg-gray-700 rounded" />
          </div>

          <!-- CI Range -->
          <div
            class="absolute top-0 bottom-0 bg-accent-cyan/20 border-l-2 border-r-2 border-accent-cyan"
            :style="{
              left: `${simulationResult.summary.ci.low * 100}%`,
              right: `${(1 - simulationResult.summary.ci.high) * 100}%`,
            }"
          />

          <!-- Win rate marker -->
          <div
            class="absolute top-1 bottom-1 w-1 bg-accent-cyan rounded"
            :style="{ left: `${simulationResult.summary.win_rate * 100}%` }"
          />

          <!-- Theoretical marker -->
          <div
            class="absolute top-1 bottom-1 w-0.5 bg-accent-amber rounded opacity-60"
            :style="{ left: `${theoreticalWinRate * 100}%` }"
          />
        </div>

        <!-- CI Labels -->
        <div class="flex justify-between mt-2 text-xs font-mono">
          <span class="text-gray-500">0%</span>
          <span class="text-accent-cyan">
            {{ formatPercent(simulationResult.summary.ci.low, 2) }} - {{ formatPercent(simulationResult.summary.ci.high, 2) }}
          </span>
          <span class="text-gray-500">100%</span>
        </div>
      </div>

      <!-- Metadata -->
      <div class="flex flex-wrap gap-2 pt-2 border-t border-border-subtle">
        <UBadge color="gray" variant="soft" size="xs">
          Seed: {{ simulationResult.meta.seed }}
        </UBadge>
        <UBadge color="gray" variant="soft" size="xs">
          Host: {{ simulationResult.meta.host_mode.replace('_', ' ') }}
        </UBadge>
        <UBadge v-if="simulationResult.meta.host_bias_p !== null" color="gray" variant="soft" size="xs">
          Bias: {{ (simulationResult.meta.host_bias_p * 100).toFixed(0) }}%
        </UBadge>
      </div>
    </div>
  </div>
</template>
