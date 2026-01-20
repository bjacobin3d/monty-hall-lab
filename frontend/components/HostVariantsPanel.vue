<script setup lang="ts">
const variants = [
  {
    id: 'fair_standard',
    name: 'Standard',
    icon: '🎯',
    color: 'cyan',
    description: 'Classic Monty Hall: host knows and always reveals a goat.',
    rules: [
      'Host knows car location',
      'Always opens a goat door',
      'Never opens your door',
      'Never reveals the car',
    ],
    winRates: {
      stay: '33.3%',
      switch: '66.7%',
    },
    switchAdvantage: true,
    explanation: 'Host\'s constrained choice transfers probability to the remaining door.',
  },
  {
    id: 'biased_open',
    name: 'Biased Host',
    icon: '⚖️',
    color: 'amber',
    description: 'Host prefers certain doors when choosing between two goats.',
    rules: [
      'Same rules as standard',
      'Prefers one door with probability p',
      'Bias is statistically detectable',
      'Switch advantage unchanged',
    ],
    winRates: {
      stay: '33.3%',
      switch: '66.7%',
    },
    switchAdvantage: true,
    explanation: 'Bias doesn\'t change optimal strategy, but creates a detectable pattern.',
  },
  {
    id: 'forgetful_host',
    name: 'Forgetful Host',
    icon: '🤷',
    color: 'rose',
    description: 'Host doesn\'t know car location. Opens a random unchosen door.',
    rules: [
      'Host doesn\'t know car location',
      'Randomly opens unchosen door',
      'May reveal the car',
      'Game dynamics change if car revealed',
    ],
    winRates: {
      stay: '~50%',
      switch: '~50%',
    },
    switchAdvantage: false,
    explanation: 'No information from host action → no switching advantage.',
  },
]

const activeVariant = ref('fair_standard')
const currentVariant = computed(() => variants.find((v) => v.id === activeVariant.value)!)

const colorClasses: Record<string, { badge: string; border: string; bg: string }> = {
  cyan: {
    badge: 'cyan',
    border: 'border-accent-cyan/30',
    bg: 'bg-accent-cyan/10',
  },
  amber: {
    badge: 'amber',
    border: 'border-accent-amber/30',
    bg: 'bg-accent-amber/10',
  },
  rose: {
    badge: 'red',
    border: 'border-accent-rose/30',
    bg: 'bg-accent-rose/10',
  },
}
</script>

<template>
  <div class="max-w-5xl mx-auto space-y-8">
    <!-- Hero Section -->
    <div class="text-center py-6">
      <h1 class="text-3xl font-bold text-white mb-4">
        Host Variants
      </h1>
      <p class="text-lg text-gray-400 max-w-2xl mx-auto">
        Different host behaviors → different optimal strategies.
      </p>
    </div>

    <!-- Variant Selector -->
    <div class="flex gap-4 justify-center flex-wrap">
      <button
        v-for="variant in variants"
        :key="variant.id"
        :class="[
          'px-6 py-4 rounded-xl border-2 transition-all duration-200',
          activeVariant === variant.id
            ? `${colorClasses[variant.color].border} ${colorClasses[variant.color].bg}`
            : 'border-border bg-background-elevated hover:border-gray-600',
        ]"
        @click="activeVariant = variant.id"
      >
        <div class="text-2xl mb-2">{{ variant.icon }}</div>
        <div class="text-sm font-medium text-white">{{ variant.name }}</div>
      </button>
    </div>

    <!-- Selected Variant Details -->
    <div
      :class="[
        'rounded-2xl border-2 overflow-hidden transition-all duration-300',
        colorClasses[currentVariant.color].border,
      ]"
    >
      <!-- Header -->
      <div :class="['px-8 py-6', colorClasses[currentVariant.color].bg]">
        <div class="flex items-center gap-4">
          <div class="text-5xl">{{ currentVariant.icon }}</div>
          <div>
            <h2 class="text-2xl font-bold text-white">{{ currentVariant.name }}</h2>
            <p class="text-gray-300 mt-1">{{ currentVariant.description }}</p>
          </div>
        </div>
      </div>

      <!-- Content -->
      <div class="bg-background-elevated p-8 space-y-8">
        <!-- Rules -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-4">Rules</h3>
          <ul class="space-y-2">
            <li
              v-for="rule in currentVariant.rules"
              :key="rule"
              class="flex items-start gap-3"
            >
              <UIcon name="i-heroicons-check-circle" class="w-5 h-5 text-gray-500 flex-shrink-0 mt-0.5" />
              <span class="text-gray-300">{{ rule }}</span>
            </li>
          </ul>
        </div>

        <!-- Win Rates -->
        <div>
          <h3 class="text-lg font-semibold text-white mb-4">Expected Win Rates</h3>
          <div class="grid grid-cols-2 gap-6">
            <div class="bg-background-muted rounded-xl p-6 text-center">
              <div class="text-sm text-gray-400 mb-2">If You Stay</div>
              <div class="text-3xl font-bold text-accent-rose font-mono">
                {{ currentVariant.winRates.stay }}
              </div>
            </div>
            <div class="bg-background-muted rounded-xl p-6 text-center">
              <div class="text-sm text-gray-400 mb-2">If You Switch</div>
              <div class="text-3xl font-bold text-accent-emerald font-mono">
                {{ currentVariant.winRates.switch }}
              </div>
            </div>
          </div>
        </div>

        <!-- Switch Advantage Indicator -->
        <div
          :class="[
            'rounded-xl p-6',
            currentVariant.switchAdvantage
              ? 'bg-accent-emerald/10 border border-accent-emerald/30'
              : 'bg-gray-500/10 border border-gray-500/30',
          ]"
        >
          <div class="flex items-center gap-4">
            <UIcon
              :name="currentVariant.switchAdvantage ? 'i-heroicons-check-circle' : 'i-heroicons-minus-circle'"
              :class="[
                'w-8 h-8',
                currentVariant.switchAdvantage ? 'text-accent-emerald' : 'text-gray-500',
              ]"
            />
            <div>
              <div class="font-semibold text-white">
                {{ currentVariant.switchAdvantage ? 'Switching is Advantageous' : 'No Switching Advantage' }}
              </div>
              <div class="text-sm text-gray-400 mt-1">
                {{ currentVariant.explanation }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Comparison Table -->
    <div class="bg-background-elevated border border-border rounded-2xl overflow-hidden">
      <div class="px-6 py-4 border-b border-border-subtle">
        <h2 class="text-lg font-semibold text-white">Quick Comparison</h2>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
            <tr class="bg-background-muted">
              <th class="px-6 py-3 text-left text-sm font-medium text-gray-400">Variant</th>
              <th class="px-6 py-3 text-center text-sm font-medium text-gray-400">Host Knows?</th>
              <th class="px-6 py-3 text-center text-sm font-medium text-gray-400">May Reveal Car?</th>
              <th class="px-6 py-3 text-center text-sm font-medium text-gray-400">Switch Wins</th>
              <th class="px-6 py-3 text-center text-sm font-medium text-gray-400">Optimal Strategy</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-border-subtle">
            <tr v-for="variant in variants" :key="variant.id">
              <td class="px-6 py-4">
                <div class="flex items-center gap-3">
                  <span class="text-xl">{{ variant.icon }}</span>
                  <span class="text-white font-medium">{{ variant.name }}</span>
                </div>
              </td>
              <td class="px-6 py-4 text-center">
                <UIcon
                  :name="variant.id !== 'forgetful_host' ? 'i-heroicons-check' : 'i-heroicons-x-mark'"
                  :class="variant.id !== 'forgetful_host' ? 'text-accent-emerald' : 'text-accent-rose'"
                  class="w-5 h-5"
                />
              </td>
              <td class="px-6 py-4 text-center">
                <UIcon
                  :name="variant.id === 'forgetful_host' ? 'i-heroicons-check' : 'i-heroicons-x-mark'"
                  :class="variant.id === 'forgetful_host' ? 'text-accent-rose' : 'text-accent-emerald'"
                  class="w-5 h-5"
                />
              </td>
              <td class="px-6 py-4 text-center font-mono text-white">
                {{ variant.winRates.switch }}
              </td>
              <td class="px-6 py-4 text-center">
                <UBadge
                  :color="variant.switchAdvantage ? 'emerald' : 'gray'"
                  variant="soft"
                >
                  {{ variant.switchAdvantage ? 'Switch' : 'Either' }}
                </UBadge>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Key Insight -->
    <div class="bg-gradient-to-br from-accent-cyan/10 to-accent-emerald/10 border border-accent-cyan/20 rounded-2xl p-8">
      <h3 class="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <UIcon name="i-heroicons-light-bulb" class="w-5 h-5 text-accent-amber" />
        Key Insight
      </h3>
      <p class="text-gray-300 leading-relaxed">
        The switching advantage comes from <strong class="text-white">host knowledge</strong>.
        A knowing host's constrained choice carries information.
        Remove that knowledge (forgetful host) and the advantage vanishes.
      </p>
    </div>
  </div>
</template>
