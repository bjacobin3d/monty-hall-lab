<template>
  <div class="min-h-screen bg-background text-gray-100">
    <NuxtPage />
  </div>
</template>

<style>
/* Global dark theme styles */
html {
  background-color: #0a0a0b;
  color-scheme: dark;
}

body {
  @apply antialiased;
}

/* Custom scrollbar for dark theme */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  @apply bg-background-subtle;
}

::-webkit-scrollbar-thumb {
  @apply bg-border rounded-full;
}

::-webkit-scrollbar-thumb:hover {
  @apply bg-gray-600;
}
</style>
