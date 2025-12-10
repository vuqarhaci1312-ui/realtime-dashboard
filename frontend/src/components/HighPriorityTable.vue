<template>
  <n-card
    :bordered="false"
    style="background: #141414; border: 1px solid #2a2a2a;"
  >
    <template #header>
      <div style="display: flex; align-items: center; justify-content: space-between;">
        <div style="display: flex; align-items: center; gap: 12px;">
          <span style="font-size: 18px; font-weight: 600; color: #fff;">
            🔥 High Priority Data
          </span>
          <n-tag type="error" :bordered="false" size="small" round>
            Instant Updates
          </n-tag>
        </div>
        <n-tag :bordered="false" size="small" type="info">
          {{ data.length }} rows
        </n-tag>
      </div>
    </template>
    
    <n-data-table
      :columns="columns"
      :data="data"
      :bordered="false"
      :single-line="false"
      size="small"
      :max-height="400"
      data-testid="high-priority-table"
    />
  </n-card>
</template>

<script setup>
import { h } from 'vue'
import { NCard, NDataTable, NTag } from 'naive-ui'

defineProps({
  data: {
    type: Array,
    required: true
  }
})

// Define table columns
const columns = [
  {
    title: 'ID',
    key: 'id',
    width: 120,
    ellipsis: {
      tooltip: true
    }
  },
  {
    title: 'Timestamp',
    key: 'timestamp',
    width: 180
  },
  {
    title: 'Value',
    key: 'value',
    width: 120,
    render: (row) => {
      return h(
        'span',
        { style: 'font-weight: 600; color: #63e2b7;' },
        row.value.toFixed(2)
      )
    }
  },
  {
    title: 'Status',
    key: 'status',
    width: 120,
    render: (row) => {
      const typeMap = {
        active: 'info',
        warning: 'warning',
        error: 'error',
        success: 'success'
      }
      return h(
        NTag,
        {
          type: typeMap[row.status] || 'default',
          bordered: false,
          size: 'small',
          round: true
        },
        { default: () => row.status.toUpperCase() }
      )
    }
  }
]
</script>
