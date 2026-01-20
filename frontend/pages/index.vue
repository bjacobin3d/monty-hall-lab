<script setup lang="ts">
const activeTab = ref(0)

const tabs = [
  { label: 'Playground', icon: 'i-heroicons-play-circle' },
  { label: 'Explanation', icon: 'i-heroicons-academic-cap' },
  { label: 'ML Lens', icon: 'i-heroicons-cpu-chip' },
  { label: 'Host Variants', icon: 'i-heroicons-user-circle' },
]
</script>

<template>
  <div class="min-h-screen bg-gradient-dark">
    <!-- Header -->
    <header class="border-b border-border-subtle bg-background/80 backdrop-blur-sm sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-accent-cyan to-accent-emerald flex items-center justify-center">
              <span class="text-xl">🚪</span>
            </div>
            <div>
              <h1 class="text-xl font-semibold text-white">Monty Hall Lab</h1>
              <p class="text-xs text-gray-500">Interactive Probability Simulation</p>
            </div>
          </div>

          <div class="flex items-center gap-4">
            <a
              href="https://github.com"
              target="_blank"
              class="text-gray-400 hover:text-white transition-colors"
            >
              <UIcon name="i-simple-icons-github" class="w-5 h-5" />
            </a>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Tab Navigation -->
      <UTabs
        v-model="activeTab"
        :items="tabs"
        class="mb-8"
        :ui="{
          list: {
            background: 'bg-background-elevated',
            marker: {
              background: 'bg-accent-cyan/20',
            },
            tab: {
              active: 'text-accent-cyan',
              inactive: 'text-gray-400',
            },
          },
        }"
      />

      <!-- Tab Content -->
      <div class="animate-fade-in">
        <!-- Playground Tab -->
        <div v-if="activeTab === 0" class="space-y-8">
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <!-- Controls Panel -->
            <div class="lg:col-span-1">
              <SimulationControls />
            </div>

            <!-- Results Panel -->
            <div class="lg:col-span-2 space-y-6">
              <ResultsSummary />
              <ConvergenceChart />
              <WinLossGrid />
            </div>
          </div>
        </div>

        <!-- Explanation Tab -->
        <div v-else-if="activeTab === 1">
          <ExplanationPanel />
        </div>

        <!-- ML Lens Tab -->
        <div v-else-if="activeTab === 2">
          <MLPanel />
        </div>

        <!-- Host Variants Tab -->
        <div v-else-if="activeTab === 3">
          <HostVariantsPanel />
        </div>
      </div>
    </main>

    <!-- Footer -->
    <footer class="border-t border-border-subtle mt-16 py-8">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <p class="text-center text-sm text-gray-500">
          Probability · Simulation · Machine Learning
        </p>
      </div>
    </footer>
  </div>
</template>
