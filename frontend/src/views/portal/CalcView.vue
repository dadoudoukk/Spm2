<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import axios from 'axios'
import * as echarts from 'echarts'

const apiBase = 'http://127.0.0.1:8000'
const essiThreshold = 2.29
const historyMaxRows = 15
const panelLoadingBg = 'rgba(5, 11, 20, 0.8)'

const formRef = ref(null)
const formParams = reactive({
  startTime: '1979-01-03 21:48:00',
  lon: 12,
  lat: 2,
  vs: 1400,
  tau: 0.1,
  u0: 412,
})

const formRules = reactive({
  startTime: [{ required: true, message: '请选择爆发时间', trigger: 'change' }],
  lon: [
    { required: true, message: '请输入经度', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        const n = Number(value)
        if (value === '' || value == null || Number.isNaN(n)) {
          callback(new Error('经度必须为有效数字'))
          return
        }
        if (n < -180 || n > 180) {
          callback(new Error('经度必须在 -180 到 180 之间'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  lat: [
    { required: true, message: '请输入纬度', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        const n = Number(value)
        if (value === '' || value == null || Number.isNaN(n)) {
          callback(new Error('纬度必须为有效数字'))
          return
        }
        if (n < -90 || n > 90) {
          callback(new Error('纬度必须在 -90 到 90 之间'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  vs: [
    { required: true, message: '请输入初速度 vs', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        const n = Number(value)
        if (value === '' || value == null || Number.isNaN(n)) {
          callback(new Error('vs 必须为数字'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  tau: [
    { required: true, message: '请输入扰动时间 tau', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        const n = Number(value)
        if (value === '' || value == null || Number.isNaN(n)) {
          callback(new Error('tau 必须为数字'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  u0: [
    { required: true, message: '请输入背景风速 u0', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        const n = Number(value)
        if (value === '' || value == null || Number.isNaN(n)) {
          callback(new Error('u0 必须为数字'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
})

const historyItems = ref([])
const predictionResult = ref(null)
const isSubmitting = ref(false)
const chartDomRef = ref(null)
let chartInstance = null

function shortenStartTimeLabel(raw) {
  if (raw == null || typeof raw !== 'string') return ''
  return /^\d{4}-/.test(raw) ? raw.slice(5) : raw
}

function pickHistorySliceForChart(items) {
  const list = Array.isArray(items) ? items : []
  return list.slice(0, historyMaxRows).reverse()
}

function buildEssiChartOption(axisLabels, seriesPoints) {
  return {
    backgroundColor: 'transparent',
    animationDuration: 600,
    grid: {
      left: 48,
      right: 28,
      top: 36,
      bottom: 40,
      containLabel: true,
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(8, 20, 40, 0.92)',
      borderColor: 'rgba(0, 242, 254, 0.35)',
      textStyle: { color: '#c5d8e8' },
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: axisLabels,
      axisLine: { lineStyle: { color: 'rgba(120, 160, 200, 0.45)' } },
      axisLabel: { color: 'rgba(140, 175, 215, 0.85)', fontSize: 11 },
      axisTick: { show: false },
      splitLine: {
        show: true,
        lineStyle: { color: 'rgba(90, 130, 175, 0.18)', type: 'dashed' },
      },
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLine: { show: true, lineStyle: { color: 'rgba(120, 160, 200, 0.45)' } },
      axisLabel: { color: 'rgba(140, 175, 215, 0.85)', fontSize: 11 },
      splitLine: {
        lineStyle: { color: 'rgba(90, 130, 175, 0.22)', type: 'dashed' },
      },
    },
    series: [
      {
        type: 'line',
        name: 'ESSI',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        showSymbol: true,
        lineStyle: {
          width: 2.5,
          color: '#00f2fe',
          shadowBlur: 12,
          shadowColor: 'rgba(0, 242, 254, 0.65)',
        },
        itemStyle: {
          color: '#00f2fe',
          borderColor: '#9ffbff',
          borderWidth: 1,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(0, 242, 254, 0.38)' },
            { offset: 1, color: 'rgba(0, 242, 254, 0)' },
          ]),
        },
        data: seriesPoints,
        markLine: {
          symbol: 'none',
          silent: false,
          lineStyle: { color: '#ff4d4f', width: 2, type: 'solid' },
          label: {
            show: true,
            position: 'end',
            formatter: '命中阈值 (2.29)',
            color: '#ff4d4f',
            fontSize: 12,
            fontWeight: 600,
          },
          data: [{ yAxis: essiThreshold }],
        },
      },
    ],
  }
}

function resizeChart() {
  chartInstance?.resize()
}

function renderEssiChart() {
  const el = chartDomRef.value
  if (!el) return
  const rows = pickHistorySliceForChart(historyItems.value)
  const axisLabels = rows.map((row) => shortenStartTimeLabel(row.start_time))
  const seriesPoints = rows.map((row) => {
    const v = Number(row.essi_value)
    const over = !Number.isNaN(v) && v >= essiThreshold
    return {
      value: Number.isNaN(v) ? null : v,
      itemStyle: over
        ? { color: '#ff4d4f', borderColor: '#ff7875', borderWidth: 2 }
        : { color: '#00f2fe', borderColor: '#b8fcff', borderWidth: 1 },
    }
  })
  const option = buildEssiChartOption(axisLabels, seriesPoints)
  if (!chartInstance) {
    chartInstance = echarts.init(el)
  }
  chartInstance.setOption(option, { notMerge: true })
}

async function fetchHistory() {
  try {
    const res = await axios.get(`${apiBase}/api/history`)
    historyItems.value = res.data.items ?? []
  } catch {
    historyItems.value = []
  }
  renderEssiChart()
}

async function submitPrediction() {
  const elForm = formRef.value
  if (!elForm) return
  try {
    await elForm.validate()
  } catch {
    return
  }
  isSubmitting.value = true
  try {
    const res = await axios.post(`${apiBase}/api/predict`, {
      start_time: formParams.startTime,
      lon: formParams.lon,
      lat: formParams.lat,
      vs: formParams.vs,
      tau: formParams.tau,
      u0: formParams.u0,
    })
    predictionResult.value = res.data
    await fetchHistory()
  } catch (e) {
    predictionResult.value = {
      ok: false,
      msg: String(e.response?.data?.detail ?? e.message),
      hit: null,
    }
  } finally {
    isSubmitting.value = false
  }
}

onMounted(() => {
  window.addEventListener('resize', resizeChart)
  fetchHistory()
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeChart)
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
})
</script>

<template>
  <div class="layoutRoot">
    <h1 class="heroTitle">
      🌌 空间天气激波传播预测平台 V1.0
    </h1>

    <div class="upperGrid">
      <div class="glassCard panelPadding">
        <div class="panelHeading">参数输入</div>
        <el-form
          ref="formRef"
          label-position="top"
          class="darkForm"
          :model="formParams"
          :rules="formRules"
        >
          <el-form-item label="爆发时间 start_time" prop="startTime">
            <el-date-picker
              v-model="formParams.startTime"
              class="fullWidthPicker"
              type="datetime"
              placeholder="选择爆发时间"
              format="YYYY-MM-DD HH:mm:ss"
              value-format="YYYY-MM-DD HH:mm:ss"
            />
          </el-form-item>
          <el-form-item label="经度 lon (°)" prop="lon">
            <el-input v-model.number="formParams.lon" type="number" />
          </el-form-item>
          <el-form-item label="纬度 lat (°)" prop="lat">
            <el-input v-model.number="formParams.lat" type="number" />
          </el-form-item>
          <el-form-item label="初速度 vs (km/s)" prop="vs">
            <el-input v-model.number="formParams.vs" type="number" />
          </el-form-item>
          <el-form-item label="扰动时间 tau (h)" prop="tau">
            <el-input v-model.number="formParams.tau" type="number" />
          </el-form-item>
          <el-form-item label="背景风速 u0 (km/s)" prop="u0">
            <el-input v-model.number="formParams.u0" type="number" />
          </el-form-item>
        </el-form>
        <el-button
          class="ctaButton"
          :loading="isSubmitting"
          @click="submitPrediction"
        >
          ▶ 启动预测
        </el-button>
      </div>

      <div
        class="glassCard panelPadding"
        v-loading="isSubmitting"
        :element-loading-background="panelLoadingBg"
      >
        <div class="panelHeading">预测结果</div>
        <div v-if="!predictionResult" class="placeholderText">
          等待参数输入...
        </div>
        <div v-else class="resultBody">
          <template v-if="predictionResult.ok !== false && predictionResult.hit === false">
            <p class="statusSafe">安全：未命中地球</p>
            <p class="metaLine">
              ESSI ≈ {{ predictionResult.essi_value?.toFixed?.(4) ?? predictionResult.essi_value }}
            </p>
          </template>
          <template v-else-if="predictionResult.ok !== false && predictionResult.hit === true">
            <p class="statusWarn">警告：激波将抵达地球！</p>
            <p class="arrivalTimeLine">
              到达时间 {{ predictionResult.arrival_time }}
            </p>
            <p class="arrivalValue">
              {{ predictionResult.transit_hours }}
              <span class="arrivalUnit">小时</span>
            </p>
            <p class="metaLine transitCaption">传播耗时（小时）</p>
            <p class="metaLine">
              ESSI ≈ {{ predictionResult.essi_value?.toFixed?.(4) ?? predictionResult.essi_value }}
            </p>
          </template>
          <template v-else>
            <p class="statusWarn">{{ predictionResult.msg }}</p>
          </template>
        </div>
      </div>
    </div>

    <div class="glassCard panelPadding historySection">
      <div class="panelHeading">历史记录 · ESSI 趋势</div>
      <div
        ref="chartDomRef"
        class="chartContainer"
        v-loading="isSubmitting"
        :element-loading-background="panelLoadingBg"
      />
    </div>
  </div>
</template>

<style scoped>
.layoutRoot {
  min-height: 100vh;
  box-sizing: border-box;
  padding: 28px 40px 48px;
  background: #050b14;
  background-image:
    radial-gradient(ellipse 120% 80% at 50% -20%, rgba(0, 180, 220, 0.12), transparent 55%),
    radial-gradient(ellipse 80% 50% at 100% 50%, rgba(0, 80, 160, 0.08), transparent 50%),
    linear-gradient(180deg, #050b14 0%, #070f1d 40%, #050b14 100%);
  color: #e8f4ff;
}

.heroTitle {
  text-align: center;
  margin: 0 0 36px;
  font-size: 1.85rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #00f2fe;
  text-shadow:
    0 0 12px rgba(0, 242, 254, 0.85),
    0 0 28px rgba(0, 200, 255, 0.45),
    0 0 48px rgba(0, 150, 255, 0.25);
}

.upperGrid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 28px;
  margin-bottom: 32px;
  max-width: 1400px;
  margin-left: auto;
  margin-right: auto;
}

@media (max-width: 960px) {
  .upperGrid {
    grid-template-columns: 1fr;
  }
}

.glassCard {
  background: rgba(16, 33, 65, 0.6);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(0, 242, 254, 0.28);
  border-radius: 14px;
  box-shadow:
    0 0 24px rgba(0, 180, 255, 0.08),
    inset 0 1px 0 rgba(255, 255, 255, 0.06);
}

.panelPadding {
  padding: 22px 26px 26px;
}

.panelHeading {
  font-size: 1rem;
  color: rgba(0, 242, 254, 0.95);
  margin-bottom: 18px;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(0, 242, 254, 0.2);
  letter-spacing: 0.04em;
}

.darkForm :deep(.el-form-item__label) {
  color: #c5d8e8 !important;
}

.darkForm :deep(.el-input__wrapper) {
  background: rgba(5, 15, 30, 0.75) !important;
  box-shadow: 0 0 0 1px rgba(0, 242, 254, 0.2) inset !important;
}

.darkForm :deep(.el-input__inner) {
  color: #e8f4ff !important;
}

.darkForm :deep(.el-form-item__error) {
  color: #ff6b81;
  font-weight: 500;
}

.fullWidthPicker {
  width: 100%;
}

.darkForm :deep(.fullWidthPicker .el-input__wrapper) {
  background: rgba(5, 15, 30, 0.75) !important;
  box-shadow: 0 0 0 1px rgba(0, 242, 254, 0.2) inset !important;
}

.darkForm :deep(.fullWidthPicker .el-input__inner) {
  color: #e8f4ff !important;
}

.ctaButton {
  width: 100%;
  margin-top: 8px;
  height: 46px;
  font-size: 1.05rem;
  font-weight: 600;
  letter-spacing: 0.12em;
  border: none;
  color: #051018 !important;
  background: linear-gradient(90deg, #00c6ff 0%, #00f2fe 50%, #00e0ff 100%);
  box-shadow:
    0 0 20px rgba(0, 242, 254, 0.55),
    0 0 40px rgba(0, 180, 255, 0.25),
    inset 0 1px 0 rgba(255, 255, 255, 0.35);
  transition: transform 0.15s ease, box-shadow 0.2s ease;
}

.ctaButton:hover {
  transform: translateY(-1px);
  box-shadow:
    0 0 28px rgba(0, 242, 254, 0.75),
    0 0 56px rgba(0, 200, 255, 0.35),
    inset 0 1px 0 rgba(255, 255, 255, 0.45);
}

.placeholderText {
  color: #8aa4bd;
  font-size: 1.1rem;
  padding: 40px 12px;
  text-align: center;
}

.resultBody {
  padding: 12px 8px;
  min-height: 160px;
}

.statusSafe {
  font-size: 1.65rem;
  font-weight: 800;
  color: #39ff14;
  text-shadow:
    0 0 14px rgba(57, 255, 20, 0.65),
    0 0 30px rgba(0, 255, 100, 0.35);
  margin: 0 0 16px;
}

.statusWarn {
  font-size: 1.65rem;
  font-weight: 800;
  color: #ff3355;
  text-shadow:
    0 0 14px rgba(255, 50, 80, 0.55),
    0 0 28px rgba(255, 0, 60, 0.3);
  margin: 0 0 20px;
}

.arrivalTimeLine {
  margin: 0 0 12px;
  font-size: 1.35rem;
  font-weight: 700;
  color: #ffee88;
  text-shadow:
    0 0 16px rgba(255, 220, 100, 0.55),
    0 0 32px rgba(255, 180, 0, 0.3);
}

.arrivalValue {
  font-size: 3.2rem;
  font-weight: 800;
  line-height: 1.2;
  margin: 0;
  color: #ffcc00;
  text-shadow:
    0 0 20px rgba(255, 200, 0, 0.5),
    0 0 40px rgba(255, 150, 0, 0.25);
}

.arrivalUnit {
  font-size: 1.4rem;
  font-weight: 600;
  color: #00f2fe;
  margin-left: 6px;
}

.transitCaption {
  margin-top: 8px !important;
}

.metaLine {
  margin-top: 16px;
  color: #9eb8d0;
  font-size: 0.95rem;
}

.historySection {
  max-width: 1400px;
  margin: 0 auto;
}

.chartContainer {
  width: 100%;
  height: 360px;
  box-sizing: border-box;
  background: rgba(16, 33, 65, 0.6);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: 10px;
  border: 1px solid rgba(0, 242, 254, 0.18);
}
</style>
