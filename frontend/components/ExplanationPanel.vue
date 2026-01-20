<script setup lang="ts">
const sections = [
  {
    title: 'The Setup',
    icon: '🚪',
    content: `Three doors: one car, two goats. You pick a door. The host (who knows where the car is) opens another door to reveal a goat. Now you choose: keep your door or switch to the remaining one?`,
  },
  {
    title: 'The Paradox',
    icon: '🤔',
    content: `Two doors remain, so 50/50 odds? Nope. Switching wins 2/3 of the time. Your initial 1/3 odds don't improve just because a door opened.`,
  },
  {
    title: 'Why Switching Wins',
    icon: '🎯',
    content: `You pick randomly (1/3 car, 2/3 goat). If you picked the car, switching loses. If you picked a goat (2/3 of the time), the host shows the other goat, and switching wins. The host's knowledge tips the odds.`,
  },
]

const bayesExplanation = {
  title: 'Bayesian View',
  steps: [
    {
      label: 'Prior',
      description: 'Each door: 1/3 chance of car.',
      formula: 'P(Car @ Door i) = 1/3',
    },
    {
      label: 'Host Action',
      description: 'Host must open a goat door (constrained choice).',
      formula: 'P(Host opens 3 | Car @ 1) = 1/2',
    },
    {
      label: 'Posterior',
      description: 'After host opens Door 3:',
      formula: 'P(Car @ 2 | Host opened 3) = 2/3',
    },
  ],
}

const intuitionBuilder = ref(0)
const intuitionSteps = [
  {
    title: '100 Doors',
    text: `Imagine 100 doors. You pick one. 1/100 chance you're right.`,
    highlight: '1% chance',
  },
  {
    title: 'Host Opens 98',
    text: 'Host opens 98 goat doors. Only yours and one other remain.',
    highlight: '98 eliminated',
  },
  {
    title: 'Switch?',
    text: 'Your door: 1/100. The other: 99/100. Host concentrated the probability.',
    highlight: '99% if you switch',
  },
]
</script>

<template>
  <div class="space-y-8 max-w-4xl mx-auto">
    <!-- Hero Section -->
    <div class="text-center py-8">
      <h1 class="text-3xl font-bold text-white mb-4">
        The Monty Hall Problem
      </h1>
      <p class="text-lg text-gray-400 max-w-2xl mx-auto">
        A probability puzzle that trips up even mathematicians.
      </p>
    </div>

    <!-- Main Explanation Cards -->
    <div class="grid gap-6 md:grid-cols-3">
      <div
        v-for="section in sections"
        :key="section.title"
        class="bg-background-elevated border border-border rounded-2xl p-6 hover:border-gray-600 transition-colors"
      >
        <div class="text-4xl mb-4">{{ section.icon }}</div>
        <h3 class="text-lg font-semibold text-white mb-3">{{ section.title }}</h3>
        <p class="text-sm text-gray-400 leading-relaxed">{{ section.content }}</p>
      </div>
    </div>

    <!-- Visual Intuition Builder -->
    <div class="bg-background-elevated border border-border rounded-2xl p-8">
      <h2 class="text-xl font-semibold text-white mb-6 flex items-center gap-3">
        <UIcon name="i-heroicons-light-bulb" class="w-6 h-6 text-accent-amber" />
        100 Doors Thought Experiment
      </h2>

      <div class="space-y-6">
        <!-- Step Indicator -->
        <div class="flex gap-2">
          <button
            v-for="(step, index) in intuitionSteps"
            :key="index"
            :class="[
              'flex-1 h-2 rounded-full transition-all duration-300',
              index <= intuitionBuilder ? 'bg-accent-cyan' : 'bg-background-muted',
            ]"
            @click="intuitionBuilder = index"
          />
        </div>

        <!-- Current Step Content -->
        <div class="bg-background-muted rounded-xl p-6 min-h-[160px]">
          <h3 class="text-lg font-medium text-white mb-3">
            {{ intuitionSteps[intuitionBuilder].title }}
          </h3>
          <p class="text-gray-400 mb-4">
            {{ intuitionSteps[intuitionBuilder].text }}
          </p>
          <UBadge color="cyan" variant="soft" size="lg">
            {{ intuitionSteps[intuitionBuilder].highlight }}
          </UBadge>
        </div>

        <!-- Navigation -->
        <div class="flex justify-between">
          <UButton
            color="gray"
            variant="ghost"
            :disabled="intuitionBuilder === 0"
            @click="intuitionBuilder--"
          >
            <UIcon name="i-heroicons-arrow-left" class="w-4 h-4 mr-2" />
            Previous
          </UButton>
          <UButton
            color="cyan"
            variant="soft"
            :disabled="intuitionBuilder === intuitionSteps.length - 1"
            @click="intuitionBuilder++"
          >
            Next
            <UIcon name="i-heroicons-arrow-right" class="w-4 h-4 ml-2" />
          </UButton>
        </div>
      </div>
    </div>

    <!-- Bayesian Analysis -->
    <div class="bg-background-elevated border border-border rounded-2xl p-8">
      <h2 class="text-xl font-semibold text-white mb-6 flex items-center gap-3">
        <UIcon name="i-heroicons-calculator" class="w-6 h-6 text-accent-emerald" />
        {{ bayesExplanation.title }}
      </h2>

      <div class="space-y-4">
        <div
          v-for="(step, index) in bayesExplanation.steps"
          :key="step.label"
          class="flex gap-4"
        >
          <div class="flex-shrink-0 w-8 h-8 rounded-full bg-accent-emerald/20 text-accent-emerald flex items-center justify-center text-sm font-bold">
            {{ index + 1 }}
          </div>
          <div class="flex-1">
            <h4 class="font-medium text-white mb-1">{{ step.label }}</h4>
            <p class="text-sm text-gray-400 mb-2">{{ step.description }}</p>
            <code class="text-xs bg-background-muted px-3 py-1.5 rounded-lg text-accent-cyan font-mono">
              {{ step.formula }}
            </code>
          </div>
        </div>
      </div>
    </div>

    <!-- Key Takeaways -->
    <div class="bg-gradient-to-br from-accent-cyan/10 to-accent-emerald/10 border border-accent-cyan/20 rounded-2xl p-8">
      <h2 class="text-xl font-semibold text-white mb-4">Summary</h2>
      <ul class="space-y-3">
        <li class="flex items-start gap-3">
          <UIcon name="i-heroicons-check-circle" class="w-5 h-5 text-accent-emerald flex-shrink-0 mt-0.5" />
          <span class="text-gray-300">Host knows where the car is → information asymmetry</span>
        </li>
        <li class="flex items-start gap-3">
          <UIcon name="i-heroicons-check-circle" class="w-5 h-5 text-accent-emerald flex-shrink-0 mt-0.5" />
          <span class="text-gray-300">Your 1/3 odds stay fixed; the other 2/3 shifts to the remaining door</span>
        </li>
        <li class="flex items-start gap-3">
          <UIcon name="i-heroicons-check-circle" class="w-5 h-5 text-accent-emerald flex-shrink-0 mt-0.5" />
          <span class="text-gray-300">Switch = 66.7% win rate, Stay = 33.3%</span>
        </li>
        <li class="flex items-start gap-3">
          <UIcon name="i-heroicons-check-circle" class="w-5 h-5 text-accent-emerald flex-shrink-0 mt-0.5" />
          <span class="text-gray-300">See "Host Variants" for what happens when the rules change</span>
        </li>
      </ul>
    </div>
  </div>
</template>
