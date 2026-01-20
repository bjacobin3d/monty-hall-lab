<script setup lang="ts">
import type { Strategy, HostMode } from '~/types/simulation'
import { randomSeed } from '~/utils/format'

const {
  simulationConfig,
  simulationLoading,
  runSimulation,
  updateConfig,
  downloadCSV,
} = useSimulation()

const strategyOptions = [
  { value: 'stay', label: 'Always Stay', description: 'Never switch' },
  { value: 'switch', label: 'Always Switch', description: 'Always switch' },
  { value: 'random', label: 'Random', description: '50/50' },
  { value: 'custom', label: 'Custom', description: 'Set probability' },
]

const hostModeOptions = [
  { value: 'fair_standard', label: 'Standard', description: 'Classic rules' },
  { value: 'biased_open', label: 'Biased Host', description: 'Prefers certain doors' },
  { value: 'forgetful_host', label: 'Forgetful Host', description: 'May reveal car' },
]

const trialPresets = [
  { value: 100, label: '100' },
  { value: 1000, label: '1K' },
  { value: 10000, label: '10K' },
  { value: 100000, label: '100K' },
  { value: 1000000, label: '1M' },
]

const localTrials = ref(simulationConfig.value.trials)
const localSeed = ref(simulationConfig.value.seed)
const localStrategy = ref<Strategy>(simulationConfig.value.strategy)
const localHostMode = ref<HostMode>(simulationConfig.value.hostMode)
const localHostBiasP = ref(simulationConfig.value.hostBiasP)
const localCustomSwitchProb = ref(simulationConfig.value.customSwitchProb)
const autoRandomizeSeed = ref(true)
const showAdvanced = ref(false)

const handleRun = async () => {
  if (autoRandomizeSeed.value) {
    localSeed.value = randomSeed()
  }

  updateConfig({
    trials: localTrials.value,
    seed: localSeed.value,
    strategy: localStrategy.value,
    hostMode: localHostMode.value,
    hostBiasP: localHostBiasP.value,
    customSwitchProb: localCustomSwitchProb.value,
  })
  await runSimulation()
}
</script>

<template>
  <div class="bg-background-elevated border border-border rounded-2xl p-6 space-y-6">
    <div class="flex items-center justify-between">
      <h2 class="text-lg font-semibold text-white">Simulation Controls</h2>
      <UBadge color="cyan" variant="soft" size="sm">
        Configure & Run
      </UBadge>
    </div>

    <!-- Strategy Selection -->
    <div class="space-y-3">
      <label class="text-sm font-medium text-gray-300">Strategy</label>
      <div class="grid grid-cols-2 gap-2">
        <button
          v-for="option in strategyOptions"
          :key="option.value"
          :class="[
            'p-3 rounded-xl border text-left transition-all duration-200',
            localStrategy === option.value
              ? 'border-accent-cyan bg-accent-cyan/10 text-white'
              : 'border-border hover:border-gray-600 text-gray-400 hover:text-white',
          ]"
          @click="localStrategy = option.value as Strategy"
        >
          <div class="font-medium text-sm">{{ option.label }}</div>
          <div class="text-xs opacity-60 mt-0.5">{{ option.description }}</div>
        </button>
      </div>
    </div>

    <!-- Custom Switch Probability (shown only for custom strategy) -->
    <div v-if="localStrategy === 'custom'" class="space-y-2">
      <div class="flex items-center justify-between">
        <label class="text-sm font-medium text-gray-300">Switch Probability</label>
        <span class="text-sm font-mono text-accent-cyan">{{ (localCustomSwitchProb * 100).toFixed(0) }}%</span>
      </div>
      <URange
        v-model="localCustomSwitchProb"
        :min="0"
        :max="1"
        :step="0.05"
        color="cyan"
      />
    </div>

    <!-- Trials -->
    <div class="space-y-3">
      <label class="text-sm font-medium text-gray-300">Number of Trials</label>
      <div class="flex gap-2 flex-wrap">
        <button
          v-for="preset in trialPresets"
          :key="preset.value"
          :class="[
            'px-3 py-1.5 rounded-lg text-sm font-medium transition-all',
            localTrials === preset.value
              ? 'bg-accent-cyan text-black'
              : 'bg-background-muted text-gray-400 hover:text-white hover:bg-background-subtle',
          ]"
          @click="localTrials = preset.value"
        >
          {{ preset.label }}
        </button>
      </div>
      <UInput
        v-model.number="localTrials"
        type="number"
        :min="1"
        :max="2000000"
        placeholder="Custom trial count"
        class="mt-2"
        :ui="{
          base: 'bg-background-muted border-border',
        }"
      />
    </div>

    <!-- Seed -->
    <div class="space-y-2">
      <label class="text-sm font-medium text-gray-300">Random Seed</label>
      <div class="flex gap-2">
        <UInput
          v-model.number="localSeed"
          type="number"
          placeholder="Seed for reproducibility"
          class="flex-1"
          :ui="{
            base: 'bg-background-muted border-border',
          }"
        />
        <UButton
          color="gray"
          variant="soft"
          icon="i-heroicons-arrow-path"
          @click="localSeed = randomSeed()"
        />
      </div>
      <UCheckbox
        v-model="autoRandomizeSeed"
        label="Auto-randomize seed on each run"
        class="mt-2"
      />
    </div>

    <!-- Advanced Options Toggle -->
    <button
      class="flex items-center gap-2 text-sm text-gray-400 hover:text-white transition-colors"
      @click="showAdvanced = !showAdvanced"
    >
      <UIcon
        :name="showAdvanced ? 'i-heroicons-chevron-down' : 'i-heroicons-chevron-right'"
        class="w-4 h-4"
      />
      Advanced Options
    </button>

    <!-- Advanced Options -->
    <div v-if="showAdvanced" class="space-y-4 pt-2 border-t border-border-subtle">
      <!-- Host Mode -->
      <div class="space-y-3">
        <label class="text-sm font-medium text-gray-300">Host Behavior</label>
        <div class="space-y-2">
          <button
            v-for="option in hostModeOptions"
            :key="option.value"
            :class="[
              'w-full p-3 rounded-xl border text-left transition-all duration-200',
              localHostMode === option.value
                ? 'border-accent-amber bg-accent-amber/10 text-white'
                : 'border-border hover:border-gray-600 text-gray-400 hover:text-white',
            ]"
            @click="localHostMode = option.value as HostMode"
          >
            <div class="font-medium text-sm">{{ option.label }}</div>
            <div class="text-xs opacity-60 mt-0.5">{{ option.description }}</div>
          </button>
        </div>
      </div>

      <!-- Host Bias (shown only for biased mode) -->
      <div v-if="localHostMode === 'biased_open'" class="space-y-2">
        <div class="flex items-center justify-between">
          <label class="text-sm font-medium text-gray-300">Host Bias (p)</label>
          <span class="text-sm font-mono text-accent-amber">{{ (localHostBiasP * 100).toFixed(0) }}%</span>
        </div>
        <URange
          v-model="localHostBiasP"
          :min="0"
          :max="1"
          :step="0.05"
          color="amber"
        />
        <p class="text-xs text-gray-500">
          Probability that host chooses the lower-numbered door when both are goats.
        </p>
      </div>
    </div>

    <!-- Action Buttons -->
    <div class="flex gap-3 pt-2">
      <UButton
        color="cyan"
        size="lg"
        class="flex-1"
        :loading="simulationLoading"
        @click="handleRun"
      >
        <UIcon name="i-heroicons-play" class="w-5 h-5 mr-2" />
        Run Simulation
      </UButton>
      <UButton
        color="gray"
        variant="soft"
        size="lg"
        icon="i-heroicons-arrow-down-tray"
        @click="downloadCSV"
      />
    </div>
  </div>
</template>
