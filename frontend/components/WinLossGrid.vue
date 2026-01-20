<script setup lang="ts">
import type { TrialSample } from '~/types/simulation'

const { simulationResult, simulationConfig, runSimulation, simulationLoading } = useSimulation()

// Reactive state for grid size
const gridSize = ref(500)
const showLabels = ref(false)

// Load samples if not present
const loadSamples = async () => {
  await runSimulation({
    ...simulationConfig.value,
    sampleRate: 0.1, // Request 10% sample (capped at 1000)
  })
}

// Generate grid data - create a virtual array of wins/losses
const gridData = computed(() => {
  if (!simulationResult.value) return []

  const samples = simulationResult.value.sample
  if (!samples || samples.length === 0) {
    // If no samples, generate synthetic data based on summary
    const { wins, losses } = simulationResult.value.summary
    const total = Math.min(wins + losses, gridSize.value)
    const winRatio = wins / (wins + losses)

    // Create a shuffled array representing wins and losses
    const data: boolean[] = []
    let remainingWins = Math.round(total * winRatio)

    for (let i = 0; i < total; i++) {
      // Probabilistically assign wins to maintain ratio
      if (remainingWins > 0 && (Math.random() < remainingWins / (total - i))) {
        data.push(true)
        remainingWins--
      } else {
        data.push(false)
      }
    }

    return data
  }

  // Use actual sample data
  return samples.slice(0, gridSize.value).map((s) => s.won)
})

// Calculate grid dimensions
const gridDimensions = computed(() => {
  const total = gridData.value.length
  if (total === 0) return { cols: 0, rows: 0 }

  // Calculate optimal grid dimensions (roughly square)
  const cols = Math.ceil(Math.sqrt(total * 1.5)) // Slightly wider than tall
  const rows = Math.ceil(total / cols)

  return { cols, rows }
})

// Stats from grid data
const gridStats = computed(() => {
  const data = gridData.value
  if (data.length === 0) return null

  const wins = data.filter((w) => w).length
  const losses = data.length - wins

  // Find longest streak
  let currentStreak = 0
  let longestWinStreak = 0
  let longestLossStreak = 0
  let currentType: boolean | null = null

  data.forEach((won) => {
    if (won === currentType) {
      currentStreak++
    } else {
      if (currentType === true) longestWinStreak = Math.max(longestWinStreak, currentStreak)
      if (currentType === false) longestLossStreak = Math.max(longestLossStreak, currentStreak)
      currentStreak = 1
      currentType = won
    }
  })

  // Check final streak
  if (currentType === true) longestWinStreak = Math.max(longestWinStreak, currentStreak)
  if (currentType === false) longestLossStreak = Math.max(longestLossStreak, currentStreak)

  return {
    wins,
    losses,
    total: data.length,
    winRate: wins / data.length,
    longestWinStreak,
    longestLossStreak,
  }
})
</script>

<template>
  <div class="bg-background-elevated border border-border rounded-2xl overflow-hidden">
    <!-- Header -->
    <div class="px-6 py-4 border-b border-border-subtle flex items-center justify-between">
      <div>
        <h2 class="text-lg font-semibold text-white">Trial Grid</h2>
        <p class="text-xs text-gray-500 mt-0.5">Each cell = 1 trial</p>
      </div>
      <div class="flex items-center gap-4">
        <div class="flex items-center gap-2">
          <label class="text-xs text-gray-400">Size:</label>
          <USelect
            v-model="gridSize"
            :options="[
              { label: '100', value: 100 },
              { label: '250', value: 250 },
              { label: '500', value: 500 },
              { label: '1000', value: 1000 },
            ]"
            size="xs"
            :ui="{ base: 'bg-background-muted border-border w-20' }"
          />
        </div>
      </div>
    </div>

    <!-- Grid Visualization -->
    <div v-if="simulationResult && gridData.length > 0" class="p-6">
      <!-- Stats Row -->
      <div v-if="gridStats" class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <div class="bg-background-muted rounded-xl p-3 text-center">
          <div class="text-2xl font-bold text-accent-emerald">{{ gridStats.wins }}</div>
          <div class="text-xs text-gray-500">Wins</div>
        </div>
        <div class="bg-background-muted rounded-xl p-3 text-center">
          <div class="text-2xl font-bold text-accent-rose">{{ gridStats.losses }}</div>
          <div class="text-xs text-gray-500">Losses</div>
        </div>
        <div class="bg-background-muted rounded-xl p-3 text-center">
          <div class="text-2xl font-bold text-accent-cyan">{{ gridStats.longestWinStreak }}</div>
          <div class="text-xs text-gray-500">Win Streak</div>
        </div>
        <div class="bg-background-muted rounded-xl p-3 text-center">
          <div class="text-2xl font-bold text-accent-amber">{{ gridStats.longestLossStreak }}</div>
          <div class="text-xs text-gray-500">Loss Streak</div>
        </div>
      </div>

      <!-- The Grid -->
      <div class="relative">
        <div
          class="grid gap-0.5 bg-background-muted rounded-lg overflow-hidden p-2"
          :style="{
            gridTemplateColumns: `repeat(${gridDimensions.cols}, 1fr)`,
          }"
        >
          <div
            v-for="(won, index) in gridData"
            :key="index"
            class="w-full pb-[100%] relative rounded-sm transition-all duration-150 hover:scale-150 hover:z-10 cursor-default"
            :class="[
              won
                ? 'bg-emerald-500 hover:bg-emerald-400'
                : 'bg-rose-500/70 hover:bg-rose-400',
            ]"
            :title="`Trial ${index + 1}: ${won ? 'Win' : 'Loss'}`"
          />
        </div>

        <!-- Overlay gradient for large grids -->
        <div
          v-if="gridData.length > 500"
          class="absolute bottom-0 left-0 right-0 h-8 bg-gradient-to-t from-background-elevated to-transparent pointer-events-none"
        />
      </div>

      <!-- Legend -->
      <div class="mt-4 flex items-center justify-center gap-6 text-xs text-gray-500">
        <div class="flex items-center gap-2">
          <div class="w-3 h-3 rounded-sm bg-emerald-500" />
          <span>Win</span>
        </div>
        <div class="flex items-center gap-2">
          <div class="w-3 h-3 rounded-sm bg-rose-500/60" />
          <span>Loss</span>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else class="p-12 flex items-center justify-center">
      <div class="text-center">
        <div class="w-16 h-16 mx-auto mb-4 rounded-2xl bg-background-muted flex items-center justify-center">
          <UIcon name="i-heroicons-squares-2x2" class="w-8 h-8 text-gray-600" />
        </div>
        <p class="text-gray-400 mb-2">No trial data</p>
        <p class="text-sm text-gray-500 mb-4">Run a simulation to visualize individual trials</p>
      </div>
    </div>
  </div>
</template>
