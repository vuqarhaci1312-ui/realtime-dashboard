<template>
  <n-card
    :bordered="false"
    style="background: #141414; border: 1px solid #2a2a2a;"
  >
    <template #header>
      <div style="display: flex; align-items: center; justify-content: space-between;">
        <div style="display: flex; align-items: center; gap: 12px;">
          <span style="font-size: 18px; font-weight: 600; color: #fff;">
            🟡 Medium Priority Data
          </span>
          <n-tag type="warning" :bordered="false" size="small" round>
            Updates every 20s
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
      data-testid="medium-priority-table"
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
    title: 'Metric Name',
    key: 'metric_name',
    width: 150,
    render: (row) => {
      return h(
        NTag,
        {
          type: 'info',
          bordered: false,
          size: 'small',
          round: true
        },
        { default: () => row.metric_name }
      )
    }
  },
  {
    title: 'Metric Value',
    key: 'metric_value',
    width: 150,
    render: (row) => {
      const value = row.metric_value
      const color = value > 70 ? '#f2c97d' : value > 40 ? '#63e2b7' : '#70c0e8'
      return h(
        'span',
        { style: `font-weight: 600; color: ${color};` },
        `${value.toFixed(2)}%`
      )
    }
  }
]
</script>
