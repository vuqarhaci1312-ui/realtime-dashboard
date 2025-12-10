<template>
  <n-config-provider :theme="darkTheme">
    <n-message-provider>
      <n-layout style="min-height: 100vh; background: #0a0a0a;">
        <!-- HEADER SECTION -->
        <!-- Bu hissədə dashboard başlığı və WebSocket bağlantı statusu göstərilir -->
        <n-layout-header
          bordered
          style="
            height: 70px;
            padding: 0 32px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #141414;
            border-bottom: 1px solid #2a2a2a;
          "
        >
          <div style="display: flex; align-items: center; gap: 16px;">
            <h1 style="margin: 0; font-size: 24px; color: #fff; font-weight: 600;">
              🚀 Realtime Monitoring Dashboard
            </h1>
          </div>
          
          <div style="display: flex; align-items: center; gap: 12px;">
            <!-- WebSocket bağlantı statusu indikatoru -->
            <!-- success / warning / error rəngləri connectionStatus-a əsaslanır -->
            <n-tag
              :type="connectionStatus === 'connected' ? 'success' : connectionStatus === 'connecting' ? 'warning' : 'error'"
              :bordered="false"
              size="medium"
              round
            >
              <template #icon>
                <span style="font-size: 8px;">●</span>
              </template>
              {{ connectionStatusText }}
            </n-tag>

            <!-- Aktiv WebSocket System Label -->
            <n-tag :bordered="false" size="medium" type="info" round>
              WebSocket Active
            </n-tag>
          </div>
        </n-layout-header>

        <!-- MAIN CONTENT SECTION -->
        <n-layout-content style="padding: 24px;">
          <n-grid :x-gap="24" :y-gap="24" :cols="1">
            
            <!-- Real-time (instant) update table -->
            <n-gi>
              <HighPriorityTable :data="highPriorityData" />
            </n-gi>

            <!-- Medium priority table (20 sec batch update) -->
            <n-gi>
              <MediumPriorityTable :data="mediumPriorityData" />
            </n-gi>

            <!-- Low priority table (30 sec batch update) -->
            <n-gi>
              <LowPriorityTable :data="lowPriorityData" />
            </n-gi>

          </n-grid>
        </n-layout-content>
      </n-layout>
    </n-message-provider>
  </n-config-provider>
</template>

<script setup>
/*
==========================================================
  FRONTEND REAL-TIME DASHBOARD LOGIC (Vue 3 + WebSocket)
==========================================================

Bu script hissəsi WebSocket bağlantısının yaradılması,
yenilənməsi, reconnect mexanizmi və high/medium/low
prioritet dataların idarə edilməsinə cavabdehdir.
*/

import { ref, onMounted, onUnmounted } from 'vue'
import {
  NConfigProvider,
  NLayout,
  NLayoutHeader,
  NLayoutContent,
  NGrid,
  NGi,
  NTag,
  NMessageProvider,
  darkTheme
} from 'naive-ui'

// Üç tabloda göstərilən komponentlər
import HighPriorityTable from './components/HighPriorityTable.vue'
import MediumPriorityTable from './components/MediumPriorityTable.vue'
import LowPriorityTable from './components/LowPriorityTable.vue'

// WebSocket instance
let ws = null

// WebSocket bağlantı statusu
const connectionStatus = ref('disconnected')
const connectionStatusText = ref('Disconnected')

// High / Medium / Low data arrays
const highPriorityData = ref([])
const mediumPriorityData = ref([])
const lowPriorityData = ref([])

// Medium və Low table üçün bufferlər
// (Yəni data dərhal göstərilmir → toplu halda periodik göstərilir)
const mediumPriorityBuffer = ref([])
const lowPriorityBuffer = ref([])

// Hər tabloda maksimum göstəriləcək sətir sayı
const MAX_ROWS = 50


/* ==========================================================
  WEBSOCKET CONNECTION FUNCTION
  Backend URL-i .env-dən oxuyur və bağlantı yaradır.
========================================================== */
function connectWebSocket() {
  // Backend WebSocket URL-i, əgər env yoxdursa 8001 fallback edir
  const backendUrl = import.meta.env.VITE_BACKEND_URL || 'ws://localhost:8001'

  // http → ws, https → wss avtomatik çevrilir
  const wsUrl = backendUrl.replace('http://', 'ws://').replace('https://', 'wss://')

  connectionStatus.value = 'connecting'
  connectionStatusText.value = 'Connecting...'

  // WebSocket endpoint (/ws/data)
  ws = new WebSocket(`${wsUrl}/ws/data`)

  // WebSocket açıldı → connection established
  ws.onopen = () => {
    console.log('✅ WebSocket Connected')
    connectionStatus.value = 'connected'
    connectionStatusText.value = 'Connected'
  }

  // Backend-dən gələn mesajlar burada qəbul edilir
  ws.onmessage = (event) => {
    try {
      const message = JSON.parse(event.data)

      // Backend “table” sahəsinə görə mesaj növünü göndərir
      if (message.table === 'high') {
        handleHighPriorityMessage(message.payload)
      } else if (message.table === 'medium') {
        handleMediumPriorityMessage(message.payload)
      } else if (message.table === 'low') {
        handleLowPriorityMessage(message.payload)
      }

    } catch (error) {
      console.error('Error parsing WebSocket message:', error)
    }
  }

  // WebSocket error
  ws.onerror = (error) => {
    console.error('WebSocket error:', error)
    connectionStatus.value = 'error'
    connectionStatusText.value = 'Error'
  }

  // WebSocket bağlananda → reconnect mexanizmi
  ws.onclose = () => {
    console.log('❌ WebSocket Disconnected')
    connectionStatus.value = 'disconnected'
    connectionStatusText.value = 'Disconnected'

    // 3 saniyədən sonra avtomatik yenidən qoşulmağa cəhd edəcək
    setTimeout(() => {
      console.log('🔄 Attempting to reconnect...')
      connectWebSocket()
    }, 3000)
  }
}


/* ==========================================================
  HIGH PRIORITY MESSAGE HANDLER
  – Real-time məlumat
  – Dərhal table-a əlavə olunur
========================================================== */
function handleHighPriorityMessage(payload) {
  highPriorityData.value.unshift(payload)

  // Max 50 sətir limit
  if (highPriorityData.value.length > MAX_ROWS) {
    highPriorityData.value = highPriorityData.value.slice(0, MAX_ROWS)
  }
}


/* ==========================================================
  MEDIUM PRIORITY MESSAGE HANDLER
  – Data dərhal table-a düşmür, buffer-də saxlanılır
  – 20 saniyədə bir yenilənir
========================================================== */
function handleMediumPriorityMessage(payload) {
  mediumPriorityBuffer.value.push(payload)
}


/* ==========================================================
  LOW PRIORITY MESSAGE HANDLER
  – Log məlumatları
  – 30 saniyə buffer-də saxlanılır
========================================================== */
function handleLowPriorityMessage(payload) {
  lowPriorityBuffer.value.push(payload)
}


/* ==========================================================
  PERIODIC TABLE UPDATES (MEDIUM → 20 SEC)
========================================================== */
function updateMediumPriorityTable() {
  if (mediumPriorityBuffer.value.length > 0) {
    // buffer → table
    mediumPriorityData.value = [
      ...mediumPriorityBuffer.value,
      ...mediumPriorityData.value
    ]

    // Max 50 row
    if (mediumPriorityData.value.length > MAX_ROWS) {
      mediumPriorityData.value = mediumPriorityData.value.slice(0, MAX_ROWS)
    }

    // buffer sıfırlanır
    mediumPriorityBuffer.value = []

    console.log('📊 Medium priority table updated')
  }
}


/* ==========================================================
  PERIODIC TABLE UPDATES (LOW → 30 SEC)
========================================================== */
function updateLowPriorityTable() {
  if (lowPriorityBuffer.value.length > 0) {
    lowPriorityData.value = [
      ...lowPriorityBuffer.value,
      ...lowPriorityData.value
    ]

    if (lowPriorityData.value.length > MAX_ROWS) {
      lowPriorityData.value = lowPriorityData.value.slice(0, MAX_ROWS)
    }

    lowPriorityBuffer.value = []

    console.log('📊 Low priority table updated')
  }
}


/* ==========================================================
  LIFECYCLE HOOKS – WebSocket və Interval idarəsi
========================================================== */

let mediumUpdateInterval = null
let lowUpdateInterval = null

onMounted(() => {
  // WebSocket bağlantısı yaradılır
  connectWebSocket()

  // Medium priority → hər 20 saniyə
  mediumUpdateInterval = setInterval(() => {
    updateMediumPriorityTable()
  }, 20000)

  // Low priority → hər 30 saniyə
  lowUpdateInterval = setInterval(() => {
    updateLowPriorityTable()
  }, 30000)
})

onUnmounted(() => {
  // App bağlananda WebSocket-i disconnect et
  if (ws) ws.close()

  // Interval-ları təmizlə
  if (mediumUpdateInterval) clearInterval(mediumUpdateInterval)
  if (lowUpdateInterval) clearInterval(lowUpdateInterval)
})
</script>

<style>
/* Basic global styles */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: #0a0a0a;
}

#app {
  width: 100%;
  min-height: 100vh;
}
</style>
