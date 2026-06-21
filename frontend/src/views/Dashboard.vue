<template>
  <div class="dashboard-container" v-loading="loading || revenueLoading || trainerLoading" element-loading-text="数据加载中..." element-loading-background="rgba(255, 255, 255, 0.9)">
    <div class="stats-grid">
      <el-card v-for="item in statsList" :key="item.label" shadow="hover">
        <div class="stat-value">{{ item.value }}</div>
        <div class="stat-label">{{ item.label }}</div>
      </el-card>
    </div>

    <div class="dashboard-section">
      <el-row :gutter="20">
        <el-col :span="12">
          <el-card title="最近寄养" header="最近寄养">
            <el-table :data="data.recent_boardings" size="small" border>
              <el-table-column prop="pet.name" label="宠物" />
              <el-table-column prop="pet.owner.name" label="主人" />
              <el-table-column prop="kennel.code" label="笼位" />
              <el-table-column prop="status" label="状态" width="90">
                <template #default="{ row }">
                  <el-tag :type="row.status === 'checked_in' ? 'success' : 'info'" size="small">{{ row.status === 'checked_in' ? '入住中' : '已退房' }}</el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
        <el-col :span="12">
          <el-card title="即将上课" header="即将上课">
            <el-table :data="data.upcoming_sessions" size="small" border>
              <el-table-column prop="session_date" label="时间" width="160">
                <template #default="{ row }">{{ fmtDate(row.session_date) }}</template>
              </el-table-column>
              <el-table-column prop="order.pet.name" label="宠物" />
              <el-table-column prop="trainer.name" label="教练" />
              <el-table-column prop="content" label="内容" />
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <el-card title="库存预警" header="库存预警" class="dashboard-section">
      <el-table :data="data.low_stock_products" size="small" border>
        <el-table-column prop="name" label="商品" />
        <el-table-column prop="category" label="分类" />
        <el-table-column prop="price" label="价格" />
        <el-table-column prop="stock" label="库存" width="90" />
      </el-table>
    </el-card>

    <el-divider content-position="left">
      <span class="divider-title">营收统计</span>
    </el-divider>

    <el-card class="dashboard-section">
      <template #header>
        <div class="card-header">
          <span>营收趋势分析</span>
          <div class="header-actions">
            <el-radio-group v-model="datePreset" size="small" @change="applyPreset">
              <el-radio-button value="week">本周</el-radio-button>
              <el-radio-button value="month">本月</el-radio-button>
              <el-radio-button value="lastWeek">上周</el-radio-button>
              <el-radio-button value="lastMonth">上月</el-radio-button>
              <el-radio-button value="custom">自定义</el-radio-button>
            </el-radio-group>
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              size="small"
              @change="onDateRangeChange"
            />
            <el-button type="primary" size="small" @click="loadRevenueStats">查询</el-button>
          </div>
        </div>
      </template>

      <div class="revenue-summary">
        <div class="summary-item">
          <div class="summary-label">销售-已收款</div>
          <div class="summary-value paid">¥{{ revenueData.summary?.sale_paid || 0 }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">销售-未收款</div>
          <div class="summary-value unpaid">¥{{ revenueData.summary?.sale_unpaid || 0 }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">寄养-已收款</div>
          <div class="summary-value paid">¥{{ revenueData.summary?.boarding_paid || 0 }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">寄养-未收款</div>
          <div class="summary-value unpaid">¥{{ revenueData.summary?.boarding_unpaid || 0 }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">训练-已收款</div>
          <div class="summary-value paid">¥{{ revenueData.summary?.training_paid || 0 }}</div>
        </div>
        <div class="summary-item">
          <div class="summary-label">训练-未收款</div>
          <div class="summary-value unpaid">¥{{ revenueData.summary?.training_unpaid || 0 }}</div>
        </div>
        <div class="summary-item total">
          <div class="summary-label">已收款合计</div>
          <div class="summary-value paid">¥{{ revenueData.summary?.total_paid || 0 }}</div>
        </div>
        <div class="summary-item total">
          <div class="summary-label">未收款合计</div>
          <div class="summary-value unpaid">¥{{ revenueData.summary?.total_unpaid || 0 }}</div>
        </div>
        <div class="summary-item total">
          <div class="summary-label">总计</div>
          <div class="summary-value grand">¥{{ revenueData.summary?.grand_total || 0 }}</div>
        </div>
      </div>

      <div ref="revenueChartRef" class="chart-container"></div>
    </el-card>

    <el-card title="教练工作量统计" header="教练工作量统计" class="dashboard-section">
      <el-table :data="trainerData.trainers || []" size="small" border>
        <el-table-column prop="trainer_name" label="教练" width="120" />
        <el-table-column prop="total_sessions" label="授课次数" width="100" align="center" />
        <el-table-column prop="total_duration_minutes" label="总时长(分钟)" width="130" align="center" />
        <el-table-column label="已收款" width="120" align="right">
          <template #default="{ row }">
            <span class="paid">¥{{ row.paid_amount || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="未收款" width="120" align="right">
          <template #default="{ row }">
            <span class="unpaid">¥{{ row.unpaid_amount || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="总收入" width="130" align="right">
          <template #default="{ row }">
            <span class="grand">¥{{ row.total_amount || 0 }}</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, nextTick, watch } from 'vue'
import { getDashboard, getRevenueStats, getTrainerStats } from '../api/dashboard.js'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const revenueLoading = ref(false)
const trainerLoading = ref(false)

const data = ref({ stats: {}, recent_boardings: [], upcoming_sessions: [], low_stock_products: [] })
const revenueData = ref({ summary: {}, trend: [] })
const trainerData = ref({ trainers: [] })

const datePreset = ref('week')
const dateRange = ref([])
const revenueChartRef = ref(null)
let revenueChart = null

const statsList = computed(() => {
  const s = data.value.stats || {}
  return [
    { label: '客户数', value: s.total_customers || 0 },
    { label: '宠物数', value: s.total_pets || 0 },
    { label: '今日入住', value: s.boarding_today || 0 },
    { label: '训练进行中', value: s.active_trainings || 0 },
    { label: '待提醒', value: s.pending_reminders || 0 },
    { label: '今日营收', value: '¥' + (s.today_revenue || 0) },
  ]
})

function fmtDate(d) {
  if (!d) return '-'
  return d.split('T').join(' ')
}

function getWeekRange() {
  const now = new Date()
  const day = now.getDay()
  const diff = now.getDate() - day + (day === 0 ? -6 : 1)
  const start = new Date(now.setDate(diff))
  const end = new Date(start)
  end.setDate(start.getDate() + 6)
  return [start, end]
}

function getMonthRange() {
  const now = new Date()
  const start = new Date(now.getFullYear(), now.getMonth(), 1)
  const end = new Date(now.getFullYear(), now.getMonth() + 1, 0)
  return [start, end]
}

function getLastWeekRange() {
  const now = new Date()
  const day = now.getDay()
  const diff = now.getDate() - day + (day === 0 ? -6 : 1)
  const end = new Date(now.setDate(diff - 1))
  const start = new Date(end)
  start.setDate(end.getDate() - 6)
  return [start, end]
}

function getLastMonthRange() {
  const now = new Date()
  const start = new Date(now.getFullYear(), now.getMonth() - 1, 1)
  const end = new Date(now.getFullYear(), now.getMonth(), 0)
  return [start, end]
}

function applyPreset(val) {
  let range = []
  switch (val) {
    case 'week':
      range = getWeekRange()
      break
    case 'month':
      range = getMonthRange()
      break
    case 'lastWeek':
      range = getLastWeekRange()
      break
    case 'lastMonth':
      range = getLastMonthRange()
      break
    case 'custom':
      return
  }
  dateRange.value = range
  loadRevenueStats()
}

function onDateRangeChange() {
  if (dateRange.value && dateRange.value.length === 2) {
    datePreset.value = 'custom'
  }
}

function formatDate(d) {
  if (!d) return ''
  const date = new Date(d)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

async function load() {
  loading.value = true
  try {
    data.value = await getDashboard()
  } catch (e) {
    ElMessage.error('加载基础数据失败')
  } finally {
    loading.value = false
  }
}

async function loadRevenueStats() {
  if (!dateRange.value || dateRange.value.length !== 2) {
    ElMessage.warning('请选择日期范围')
    return
  }
  revenueLoading.value = true
  trainerLoading.value = true
  try {
    await new Promise(resolve => setTimeout(resolve, 300))
    const params = {
      start_date: formatDate(dateRange.value[0]),
      end_date: formatDate(dateRange.value[1])
    }
    const [revenueRes, trainerRes] = await Promise.all([
      getRevenueStats(params),
      getTrainerStats(params)
    ])
    revenueData.value = revenueRes
    trainerData.value = trainerRes
    await nextTick()
    renderRevenueChart()
  } catch (e) {
    ElMessage.error('加载统计数据失败')
  } finally {
    revenueLoading.value = false
    trainerLoading.value = false
  }
}

function renderRevenueChart() {
  if (!revenueChartRef.value) return
  if (!revenueChart) {
    revenueChart = echarts.init(revenueChartRef.value)
  }

  const trend = revenueData.value.trend || []
  const dates = trend.map(t => t.date)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: function(params) {
        let html = params[0].axisValue + '<br/>'
        params.forEach(p => {
          html += `${p.marker}${p.seriesName}: ¥${p.value || 0}<br/>`
        })
        return html
      }
    },
    legend: {
      data: ['销售-已收款', '销售-未收款', '寄养-已收款', '寄养-未收款', '训练-已收款', '训练-未收款']
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: {
        rotate: dates.length > 15 ? 45 : 0,
        fontSize: 10
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: '¥{value}'
      }
    },
    series: [
      {
        name: '销售-已收款',
        type: 'bar',
        stack: 'sale',
        data: trend.map(t => t.sale_paid),
        itemStyle: { color: '#67C23A' }
      },
      {
        name: '销售-未收款',
        type: 'bar',
        stack: 'sale',
        data: trend.map(t => t.sale_unpaid),
        itemStyle: { color: '#E6A23C' }
      },
      {
        name: '寄养-已收款',
        type: 'bar',
        stack: 'boarding',
        data: trend.map(t => t.boarding_paid),
        itemStyle: { color: '#409EFF' }
      },
      {
        name: '寄养-未收款',
        type: 'bar',
        stack: 'boarding',
        data: trend.map(t => t.boarding_unpaid),
        itemStyle: { color: '#F56C6C' }
      },
      {
        name: '训练-已收款',
        type: 'bar',
        stack: 'training',
        data: trend.map(t => t.training_paid),
        itemStyle: { color: '#909399' }
      },
      {
        name: '训练-未收款',
        type: 'bar',
        stack: 'training',
        data: trend.map(t => t.training_unpaid),
        itemStyle: { color: '#8e44ad' }
      }
    ]
  }

  revenueChart.setOption(option)
}

window.addEventListener('resize', () => {
  revenueChart && revenueChart.resize()
})

onMounted(() => {
  load()
  applyPreset('week')
})

watch(datePreset, (val) => {
  if (val !== 'custom') {
    applyPreset(val)
  }
})
</script>

<style scoped>
.dashboard-container {
  position: relative;
  min-height: 100vh;
  padding: 20px;
}
.stats-grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 16px; margin-bottom: 20px; }
.stat-value { font-size: 24px; font-weight: 700; color: #00b894; }
.stat-label { font-size: 13px; color: #666; margin-top: 4px; }
.dashboard-section { margin-bottom: 20px; }

.divider-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.revenue-summary {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 24px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.summary-item {
  text-align: center;
  padding: 12px;
  background: #fff;
  border-radius: 6px;
}

.summary-item.total {
  background: #ecf5ff;
}

.summary-label {
  font-size: 13px;
  color: #606266;
  margin-bottom: 6px;
}

.summary-value {
  font-size: 20px;
  font-weight: 700;
}

.summary-value.paid {
  color: #67C23A;
}

.summary-value.unpaid {
  color: #E6A23C;
}

.summary-value.grand {
  color: #409EFF;
  font-size: 22px;
}

.chart-container {
  width: 100%;
  height: 400px;
}

.paid {
  color: #67C23A;
  font-weight: 600;
}

.unpaid {
  color: #E6A23C;
  font-weight: 600;
}

.grand {
  color: #409EFF;
  font-weight: 700;
}
</style>
