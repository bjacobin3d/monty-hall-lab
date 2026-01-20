<script setup lang="ts">
import type { HostMode } from '~/types/simulation'
import { formatPercent, randomSeed } from '~/utils/format'

const {
  mlConfig,
  mlResult,
  mlLoading,
  mlError,
  trainModel,
  updateMLConfig,
} = useSimulation()

const localTrials = ref(mlConfig.value.trials)
const localSeed = ref(mlConfig.value.seed)
const localHostMode = ref<HostMode>(mlConfig.value.hostMode)
const localHostBiasP = ref(mlConfig.value.hostBiasP)
const localInferBias = ref(mlConfig.value.inferHostBias)
const autoRandomizeSeed = ref(true)

const handleTrain = async () => {
  if (autoRandomizeSeed.value) {
    localSeed.value = randomSeed()
  }

  updateMLConfig({
    trials: localTrials.value,
    seed: localSeed.value,
    hostMode: localHostMode.value,
    hostBiasP: localHostBiasP.value,
    inferHostBias: localInferBias.value,
  })
  await trainModel()
}
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-8">
    <!-- Hero Section -->
    <div class="text-center py-6">
      <h1 class="text-3xl font-bold text-white mb-4">
        ML Lens
      </h1>
      <p class="text-lg text-gray-400 max-w-2xl mx-auto">
        Train a model to discover the switching advantage from data alone.
      </p>
    </div>

    <div class="grid lg:grid-cols-2 gap-8">
      <!-- Training Controls -->
      <div class="bg-background-elevated border border-border rounded-2xl p-6 space-y-6">
        <div class="flex items-center justify-between">
          <h2 class="text-lg font-semibold text-white">Train Model</h2>
          <UBadge color="purple" variant="soft" size="sm">
            Logistic Regression
          </UBadge>
        </div>

        <!-- Training Trials -->
        <div class="space-y-2">
          <label class="text-sm font-medium text-gray-300">Training Data Size</label>
          <UInput
            v-model.number="localTrials"
            type="number"
            :min="100"
            :max="500000"
            placeholder="Number of trials for training"
            :ui="{
              base: 'bg-background-muted border-border',
            }"
          />
          <p class="text-xs text-gray-500">
            More data = more accurate estimates, but takes longer
          </p>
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
              title="Randomize seed"
            />
          </div>
          <UCheckbox
            v-model="autoRandomizeSeed"
            label="Auto-randomize seed on each training"
            class="mt-2"
          />
        </div>

        <!-- Host Mode -->
        <div class="space-y-2">
          <label class="text-sm font-medium text-gray-300">Host Behavior</label>
          <USelectMenu
            v-model="localHostMode"
            :options="[
              { value: 'fair_standard', label: 'Standard (Classic)' },
              { value: 'biased_open', label: 'Biased Host' },
              { value: 'forgetful_host', label: 'Forgetful Host' },
            ]"
            value-attribute="value"
            option-attribute="label"
            :ui="{
              base: 'bg-background-muted border-border',
            }"
          />
        </div>

        <!-- Host Bias (conditional) -->
        <div v-if="localHostMode === 'biased_open'" class="space-y-2">
          <div class="flex items-center justify-between">
            <label class="text-sm font-medium text-gray-300">Host Bias (p)</label>
            <span class="text-sm font-mono text-accent-purple">{{ formatPercent(localHostBiasP) }}</span>
          </div>
          <URange
            v-model="localHostBiasP"
            :min="0"
            :max="1"
            :step="0.05"
            color="purple"
          />
          <UCheckbox
            v-model="localInferBias"
            label="Try to infer host bias from data"
            class="mt-3"
          />
        </div>

        <!-- Train Button -->
        <UButton
          color="purple"
          size="lg"
          class="w-full"
          :loading="mlLoading"
          @click="handleTrain"
        >
          <UIcon name="i-heroicons-cpu-chip" class="w-5 h-5 mr-2" />
          Train Model
        </UButton>

        <!-- Error Display -->
        <UAlert
          v-if="mlError"
          color="red"
          variant="soft"
          :title="mlError"
          icon="i-heroicons-exclamation-triangle"
        />
      </div>

      <!-- Results Panel -->
      <div class="bg-background-elevated border border-border rounded-2xl overflow-hidden">
        <div class="px-6 py-4 border-b border-border-subtle">
          <h2 class="text-lg font-semibold text-white">Model Results</h2>
        </div>

        <!-- Loading State -->
        <div v-if="mlLoading" class="p-12 flex items-center justify-center">
          <div class="flex flex-col items-center gap-4">
            <UIcon name="i-heroicons-arrow-path" class="w-8 h-8 text-purple-500 animate-spin" />
            <p class="text-gray-400">Training model...</p>
          </div>
        </div>

        <!-- Empty State -->
        <div v-else-if="!mlResult" class="p-12 flex items-center justify-center">
          <div class="text-center">
            <div class="w-16 h-16 mx-auto mb-4 rounded-2xl bg-background-muted flex items-center justify-center">
              <UIcon name="i-heroicons-cpu-chip" class="w-8 h-8 text-gray-600" />
            </div>
            <p class="text-gray-400 mb-2">No model trained yet</p>
            <p class="text-sm text-gray-500">Train a model to see what ML discovers</p>
          </div>
        </div>

        <!-- Results -->
        <div v-else class="p-6 space-y-6">
          <!-- Win Probabilities - The Main Finding -->
          <div class="bg-gradient-to-br from-purple-500/10 to-cyan-500/10 rounded-xl p-6">
            <h3 class="text-sm font-medium text-gray-400 mb-4">Model's Predicted Win Probabilities</h3>
            <div class="grid grid-cols-2 gap-6">
              <div class="text-center">
                <div class="text-3xl font-bold text-accent-rose font-mono">
                  {{ formatPercent(mlResult.predicted_win_probabilities.p_win_stay) }}
                </div>
                <div class="text-sm text-gray-400 mt-1">If You Stay</div>
              </div>
              <div class="text-center">
                <div class="text-3xl font-bold text-accent-emerald font-mono">
                  {{ formatPercent(mlResult.predicted_win_probabilities.p_win_switch) }}
                </div>
                <div class="text-sm text-gray-400 mt-1">If You Switch</div>
              </div>
            </div>
          </div>

          <!-- Coefficients -->
          <div class="space-y-3">
            <h3 class="text-sm font-medium text-gray-400">Model Coefficients</h3>
            <div class="grid grid-cols-2 gap-4">
              <div class="bg-background-muted rounded-lg p-4">
                <div class="text-xs text-gray-500 mb-1">Intercept</div>
                <div class="text-lg font-mono text-white">
                  {{ mlResult.coef.intercept.toFixed(4) }}
                </div>
              </div>
              <div class="bg-background-muted rounded-lg p-4">
                <div class="text-xs text-gray-500 mb-1">Switch Coefficient</div>
                <div :class="[
                  'text-lg font-mono',
                  mlResult.coef.switch_coef > 0 ? 'text-accent-emerald' : 'text-accent-rose',
                ]">
                  {{ mlResult.coef.switch_coef > 0 ? '+' : '' }}{{ mlResult.coef.switch_coef.toFixed(4) }}
                </div>
              </div>
            </div>
            <p class="text-xs text-gray-500">
              A positive switch coefficient means switching increases win probability.
            </p>
          </div>

          <!-- Metrics -->
          <div class="space-y-3">
            <h3 class="text-sm font-medium text-gray-400">Model Metrics</h3>
            <div class="grid grid-cols-3 gap-3">
              <div class="bg-background-muted rounded-lg p-3 text-center">
                <div class="text-xs text-gray-500 mb-1">Accuracy</div>
                <div class="text-sm font-mono text-white">
                  {{ formatPercent(mlResult.metrics.accuracy) }}
                </div>
              </div>
              <div class="bg-background-muted rounded-lg p-3 text-center">
                <div class="text-xs text-gray-500 mb-1">Log Loss</div>
                <div class="text-sm font-mono text-white">
                  {{ mlResult.metrics.log_loss.toFixed(4) }}
                </div>
              </div>
              <div class="bg-background-muted rounded-lg p-3 text-center">
                <div class="text-xs text-gray-500 mb-1">ROC AUC</div>
                <div class="text-sm font-mono text-white">
                  {{ mlResult.metrics.roc_auc ? mlResult.metrics.roc_auc.toFixed(4) : 'N/A' }}
                </div>
              </div>
            </div>
          </div>

          <!-- Host Bias Estimate (if applicable) -->
          <div v-if="mlResult.host_bias_estimate !== null" class="bg-accent-amber/10 border border-accent-amber/20 rounded-xl p-4">
            <h3 class="text-sm font-medium text-accent-amber mb-2">Inferred Host Bias</h3>
            <div class="text-2xl font-bold text-white font-mono">
              {{ formatPercent(mlResult.host_bias_estimate) }}
            </div>
            <p class="text-xs text-gray-400 mt-2">
              The model estimated the host's preference for the lower-numbered door.
            </p>
          </div>

          <!-- Interpretation -->
          <div class="border-t border-border-subtle pt-4">
            <h3 class="text-sm font-medium text-gray-400 mb-2">Interpretation</h3>
            <p class="text-sm text-gray-300 leading-relaxed">
              {{ mlResult.notes }}
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- Educational Callout -->
    <div class="bg-background-elevated border border-border rounded-2xl p-6">
      <h3 class="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <UIcon name="i-heroicons-academic-cap" class="w-5 h-5 text-accent-cyan" />
        How It Works
      </h3>
      <div class="grid md:grid-cols-2 gap-6">
        <div>
          <h4 class="font-medium text-white mb-2">Method</h4>
          <p class="text-sm text-gray-400">
            Generate trials with both strategies, train logistic regression.
            Model learns P(win|switched) from data—no rules encoded.
          </p>
        </div>
        <div>
          <h4 class="font-medium text-white mb-2">Result</h4>
          <p class="text-sm text-gray-400">
            Positive switch coefficient = switching helps.
            The model rediscovers the 2/3 advantage empirically.
          </p>
        </div>
      </div>
    </div>
  </div>
</template>
