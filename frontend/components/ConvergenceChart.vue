<script setup lang="ts">
const { simulationResult, simulationConfig, simulationHistory } = useSimulation()

const showComparison = ref(false)

// Helper to format strategy name for display
const formatStrategy = (strategy: string) => {
  const labels: Record<string, string> = {
    stay: 'Stay',
    switch: 'Switch',
    random: 'Random',
    custom: 'Custom',
  }
  return labels[strategy] || strategy
}

const chartOptions = computed(() => {
  if (!simulationResult.value) return null

  const data = simulationResult.value.convergence
  const strategy = simulationConfig.value.strategy
  const currentStrategyLabel = formatStrategy(strategy)

  // Determine theoretical line based on strategy
  const theoreticalValue = strategy === 'switch' ? 2 / 3 : strategy === 'stay' ? 1 / 3 : 0.5

  const series: any[] = [
    {
      name: currentStrategyLabel,
      type: 'line',
      data: data.map((point) => [point.n, point.win_rate]),
      smooth: true,
      lineStyle: {
        color: '#00d9ff',
        width: 2,
      },
      itemStyle: {
        color: '#00d9ff',
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(0, 217, 255, 0.2)' },
            { offset: 1, color: 'rgba(0, 217, 255, 0)' },
          ],
        },
      },
      markLine: {
        silent: true,
        lineStyle: {
          color: '#f59e0b',
          type: 'dashed',
          width: 1,
        },
        data: [
          {
            yAxis: theoreticalValue,
            label: {
              formatter: `Theoretical: ${(theoreticalValue * 100).toFixed(1)}%`,
              color: '#f59e0b',
              fontSize: 10,
            },
          },
        ],
      },
    },
  ]

  // Add historical comparison lines
  if (showComparison.value && simulationHistory.value.length > 1) {
    simulationHistory.value.slice(1, 4).forEach((histResult, index) => {
      const colors = ['#10b981', '#f43f5e', '#8b5cf6']
      const histStrategy = histResult.meta?.strategy || 'Unknown'
      const histLabel = formatStrategy(histStrategy)
      series.push({
        name: histLabel,
        type: 'line',
        data: histResult.convergence.map((point) => [point.n, point.win_rate]),
        smooth: true,
        lineStyle: {
          color: colors[index],
          width: 1,
          opacity: 0.6,
        },
        itemStyle: {
          color: colors[index],
        },
      })
    })
  }

  return {
    backgroundColor: 'transparent',
    grid: {
      top: 40,
      right: 40,
      bottom: 40,
      left: 60,
      containLabel: true,
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#1f1f23',
      borderColor: '#27272a',
      textStyle: {
        color: '#e5e5e5',
        fontSize: 12,
      },
      axisPointer: {
        type: 'cross',
        crossStyle: {
          color: '#6b7280',
        },
      },
      formatter: (params: any) => {
        if (!params || params.length === 0) return ''

        // Get the trial number from first point
        const trial = params[0].data[0]
        let html = `<strong>Trial ${trial.toLocaleString()}</strong>`

        // Show all series that have data at this point
        params.forEach((param: any) => {
          const color = param.color
          const name = param.seriesName
          const value = param.data[1]
          html += `<br/><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${color};margin-right:6px;"></span>${name}: ${(value * 100).toFixed(2)}%`
        })

        return html
      },
    },
    legend: {
      show: showComparison.value && simulationHistory.value.length > 1,
      top: 0,
      textStyle: {
        color: '#9ca3af',
        fontSize: 11,
      },
    },
    xAxis: {
      type: 'value',
      name: 'Trials',
      nameLocation: 'middle',
      nameGap: 30,
      nameTextStyle: {
        color: '#9ca3af',
        fontSize: 12,
      },
      axisLine: {
        lineStyle: {
          color: '#27272a',
        },
      },
      axisLabel: {
        color: '#6b7280',
        fontSize: 10,
        formatter: (value: number) => {
          if (value >= 1000000) return `${value / 1000000}M`
          if (value >= 1000) return `${value / 1000}K`
          return value
        },
      },
      splitLine: {
        lineStyle: {
          color: '#1e1e21',
        },
      },
    },
    yAxis: {
      type: 'value',
      name: 'Win Rate',
      nameLocation: 'middle',
      nameGap: 45,
      nameTextStyle: {
        color: '#9ca3af',
        fontSize: 12,
      },
      min: 0,
      max: 1,
      axisLine: {
        lineStyle: {
          color: '#27272a',
        },
      },
      axisLabel: {
        color: '#6b7280',
        fontSize: 10,
        formatter: (value: number) => `${(value * 100).toFixed(0)}%`,
      },
      splitLine: {
        lineStyle: {
          color: '#1e1e21',
        },
      },
    },
    series,
  }
})
</script>

<template>
  <div class="bg-background-elevated border border-border rounded-2xl overflow-hidden">
    <!-- Header -->
    <div class="px-6 py-4 border-b border-border-subtle flex items-center justify-between">
      <h2 class="text-lg font-semibold text-white">Convergence</h2>
      <div class="flex items-center gap-3">
        <UToggle
          v-if="simulationHistory.length > 1"
          v-model="showComparison"
          :disabled="!simulationResult"
        />
        <span v-if="simulationHistory.length > 1" class="text-sm text-gray-400">
          Compare runs
        </span>
      </div>
    </div>

    <!-- Chart - Client Only to avoid SSR issues with ECharts -->
    <div v-if="simulationResult" class="p-4">
      <ClientOnly>
        <EChartsRenderer
          :option="chartOptions"
          style="height: 300px; width: 100%"
        />
        <template #fallback>
          <div class="h-[300px] flex items-center justify-center">
            <UIcon name="i-heroicons-arrow-path" class="w-6 h-6 text-gray-500 animate-spin" />
          </div>
        </template>
      </ClientOnly>
    </div>

    <!-- Empty State -->
    <div v-else class="p-12 flex items-center justify-center">
      <div class="text-center">
        <div class="w-16 h-16 mx-auto mb-4 rounded-2xl bg-background-muted flex items-center justify-center">
          <UIcon name="i-heroicons-chart-bar" class="w-8 h-8 text-gray-600" />
        </div>
        <p class="text-gray-400 mb-2">No convergence data</p>
        <p class="text-sm text-gray-500">Run a simulation to see the win rate converge</p>
      </div>
    </div>

    <!-- Legend / Info -->
    <div v-if="simulationResult" class="px-6 py-3 border-t border-border-subtle flex items-center gap-4 text-xs text-gray-500">
      <div class="flex items-center gap-2">
        <div class="w-3 h-0.5 bg-accent-cyan rounded" />
        <span>Observed win rate</span>
      </div>
      <div class="flex items-center gap-2">
        <div class="w-3 h-0.5 bg-accent-amber rounded" />
        <span>Theoretical value</span>
      </div>
    </div>
  </div>
</template>
