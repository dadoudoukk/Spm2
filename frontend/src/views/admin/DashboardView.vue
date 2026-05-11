<script setup>
import { ref, computed, reactive, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Download,
  Plus,
  Edit,
  CircleClose,
  Search,
  RefreshLeft,
  Lock,
  Key,
  Sunny,
  Moon,
} from '@element-plus/icons-vue'
import axios from 'axios'

const router = useRouter()
const apiBase = 'http://127.0.0.1:8000'
const historyItems = ref([])
const totalRequests = ref(0)
const shockHitRate = ref('0%')
const runningDays = ref(0)
const activeMenu = ref('monitor')
const announcementText = ref('')
const savingAnnouncement = ref(false)
const logDateRange = ref(null)
const logOperatorFilter = ref('')
const userSearchKeyword = ref('')
const userCurrentPage = ref(1)
const logCurrentPage = ref(1)
const exportPredictionCount = 52410
const exportLogsCount = 198762
const isLightMode = ref(true)
const tablesLoadingBg = computed(() =>
  isLightMode.value ? 'rgba(240, 242, 245, 0.92)' : 'rgba(5, 11, 20, 0.8)',
)
const usersTableLoading = ref(false)
const logsTableLoading = ref(false)
const securityFormRef = ref(null)
const securityForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const securityRules = reactive({
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        if (securityForm.confirmPassword && value !== securityForm.confirmPassword) {
          callback(new Error('两次输入的密码不一致'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
  confirmPassword: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    {
      validator: (_rule, value, callback) => {
        if (value !== securityForm.newPassword) {
          callback(new Error('两次输入的密码不一致'))
          return
        }
        callback()
      },
      trigger: 'blur',
    },
  ],
})

const breadcrumbLeaf = computed(() => {
  const titles = {
    monitor: '预测数据监控',
    announcement: '系统公告管理',
    users: '用户权限管理',
    logs: '系统操作日志',
    export: '数据导出中心',
    profile: '个人安全设置',
  }
  return titles[activeMenu.value] || ''
})

const userTableRows = [
  {
    id: 1001,
    username: 'admin',
    role: '超级管理员',
    status: '正常',
    createdAt: '2024-01-08 09:20:15',
  },
  {
    id: 1002,
    username: 'test',
    role: '普通操作员',
    status: '正常',
    createdAt: '2024-03-12 14:06:42',
  },
  {
    id: 1003,
    username: 'ops_li',
    role: '普通操作员',
    status: '禁用',
    createdAt: '2024-06-01 11:33:09',
  },
]

const logTableRows = [
  {
    logId: 'L-20260110001',
    operator: 'admin',
    actionType: '登录系统',
    ip: '192.168.1.10',
    operatedAt: '2026-01-10 08:12:03',
    result: '成功',
  },
  {
    logId: 'L-20260110002',
    operator: 'test',
    actionType: '修改公告',
    ip: '192.168.1.21',
    operatedAt: '2026-01-10 09:45:18',
    result: '成功',
  },
  {
    logId: 'L-20260110003',
    operator: 'admin',
    actionType: '执行预测',
    ip: '192.168.1.10',
    operatedAt: '2026-01-10 10:22:51',
    result: '成功',
  },
  {
    logId: 'L-20260110004',
    operator: 'test',
    actionType: '登录系统',
    ip: '192.168.1.33',
    operatedAt: '2026-01-10 13:08:27',
    result: '成功',
  },
  {
    logId: 'L-20260110005',
    operator: 'admin',
    actionType: '修改公告',
    ip: '192.168.1.10',
    operatedAt: '2026-01-10 16:55:40',
    result: '失败',
  },
]

const tableRows = computed(() => historyItems.value)

function rowIsHit(row) {
  return row.arrival_time != null && String(row.arrival_time).trim() !== ''
}

function formatRate(n) {
  if (!Number.isFinite(n)) return '0%'
  return `${(n * 100).toFixed(1)}%`
}

function computeStats(items) {
  const list = Array.isArray(items) ? items : []
  totalRequests.value = list.length
  if (list.length === 0) {
    shockHitRate.value = '0%'
    runningDays.value = 0
    return
  }
  const hits = list.filter(rowIsHit).length
  shockHitRate.value = formatRate(hits / list.length)
  let minTs = null
  for (const row of list) {
    const t = row.created_at ? Date.parse(row.created_at) : NaN
    if (!Number.isNaN(t)) {
      if (minTs == null || t < minTs) minTs = t
    }
  }
  if (minTs == null) {
    runningDays.value = 30
    return
  }
  const diff = Date.now() - minTs
  runningDays.value = Math.max(1, Math.ceil(diff / 86400000))
}

async function loadHistory() {
  try {
    const res = await axios.get(`${apiBase}/api/history`)
    const items = (res.data && res.data.items) || []
    historyItems.value = items
    computeStats(items)
  } catch {
    historyItems.value = []
    computeStats([])
  }
}

async function loadAnnouncement() {
  try {
    const res = await axios.get(`${apiBase}/api/config`)
    if (res.data && typeof res.data.announcement === 'string') {
      announcementText.value = res.data.announcement
    }
  } catch {
    announcementText.value = ''
  }
}

async function saveAnnouncement() {
  savingAnnouncement.value = true
  try {
    const res = await axios.post(`${apiBase}/api/config`, {
      announcement: announcementText.value,
    })
    if (res.data && res.data.ok) {
      ElMessage.success('公告已保存并发布')
    } else {
      ElMessage.error('保存失败')
    }
  } catch {
    ElMessage.error('保存失败，请检查后端服务')
  } finally {
    savingAnnouncement.value = false
  }
}

function pulseUsersTableLoading() {
  usersTableLoading.value = true
  window.setTimeout(() => {
    usersTableLoading.value = false
  }, 500)
}

function pulseLogsTableLoading() {
  logsTableLoading.value = true
  window.setTimeout(() => {
    logsTableLoading.value = false
  }, 500)
}

function handleMenuSelect(index) {
  activeMenu.value = index
  if (index === 'users') {
    pulseUsersTableLoading()
  }
  if (index === 'logs') {
    pulseLogsTableLoading()
  }
}

function logout() {
  localStorage.removeItem('token')
  router.push('/admin/login')
}

function handleAddAdmin() {
  ElMessage.success('已打开新增管理员向导')
}

function handleUserEdit(row) {
  ElMessage.info(`编辑用户：${row.username}`)
}

function handleUserDisable(row) {
  ElMessage.warning(`已请求禁用：${row.username}`)
}

function handleLogSearch() {
  pulseLogsTableLoading()
  ElMessage.success('已应用筛选条件')
}

function handleLogReset() {
  logOperatorFilter.value = ''
  logDateRange.value = null
  pulseLogsTableLoading()
  ElMessage.info('筛选条件已重置')
}

function handleBatchUserExport() {
  ElMessage.success('批量导出任务已创建')
}

function handleExportPrediction() {
  ElMessage.success('导出任务已加入后台队列')
}

function handleExportLogs() {
  ElMessage.success('导出任务已加入后台队列')
}

async function handleSecuritySubmit() {
  const formEl = securityFormRef.value
  if (!formEl) return
  try {
    await formEl.validate()
  } catch {
    return
  }
  ElMessage.success('密码已更新')
  securityForm.oldPassword = ''
  securityForm.newPassword = ''
  securityForm.confirmPassword = ''
  formEl.clearValidate()
}

const menuBgColor = computed(() => (isLightMode.value ? '#ffffff' : '#020408'))
const menuTextColor = computed(() => (isLightMode.value ? '#303133' : '#9ab0c8'))
const menuActiveColor = computed(() => (isLightMode.value ? '#409eff' : '#00f2fe'))

watch(isLightMode, () => {
  window.setTimeout(() => {
    window.dispatchEvent(new Event('resize'))
  }, 50)
})

onMounted(() => {
  usersTableLoading.value = true
  logsTableLoading.value = true
  window.setTimeout(() => {
    usersTableLoading.value = false
    logsTableLoading.value = false
  }, 500)
  loadHistory()
  loadAnnouncement()
})
</script>

<template>
  <el-container class="dashOuter" :class="isLightMode ? 'light-theme' : 'dark-theme'">
    <el-aside width="200px" class="dashAside">
      <div class="asideBrand">管理控制台</div>
      <el-menu
        class="dashMenu"
        :default-active="activeMenu"
        :background-color="menuBgColor"
        :text-color="menuTextColor"
        :active-text-color="menuActiveColor"
        @select="handleMenuSelect"
      >
        <el-menu-item index="monitor">
          <span>预测数据监控</span>
        </el-menu-item>
        <el-menu-item index="announcement">
          <span>系统公告管理</span>
        </el-menu-item>
        <el-menu-item index="users">
          <span>用户权限管理</span>
        </el-menu-item>
        <el-menu-item index="logs">
          <span>系统操作日志</span>
        </el-menu-item>
        <el-menu-item index="export">
          <span>数据导出中心</span>
        </el-menu-item>
        <el-menu-item index="profile">
          <span>个人安全设置</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container class="dashInner">
      <el-header class="dashHeader">
        <div class="headerToolbar">
          <el-switch
            v-model="isLightMode"
            class="themeSwitch"
            size="large"
            :active-action-icon="Sunny"
            :inactive-action-icon="Moon"
          />
          <el-button class="logoutBtn" @click="logout">退出登录</el-button>
        </div>
      </el-header>
      <el-main class="dashMain">
        <div class="mainBreadcrumbBar">
          <el-breadcrumb separator="/" class="dashBreadcrumb">
            <el-breadcrumb-item>管理控制台</el-breadcrumb-item>
            <el-breadcrumb-item>{{ breadcrumbLeaf }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="mainWorkspace">
        <template v-if="activeMenu === 'monitor'">
          <el-row :gutter="16" class="statRow">
            <el-col :xs="24" :sm="8">
              <el-card class="statCard" shadow="never">
                <div class="statLabel">系统运行天数</div>
                <div class="statValue">{{ runningDays }}</div>
              </el-card>
            </el-col>
            <el-col :xs="24" :sm="8">
              <el-card class="statCard" shadow="never">
                <div class="statLabel">总预测请求数</div>
                <div class="statValue">{{ totalRequests }}</div>
              </el-card>
            </el-col>
            <el-col :xs="24" :sm="8">
              <el-card class="statCard" shadow="never">
                <div class="statLabel">高危激波检出率</div>
                <div class="statValue">{{ shockHitRate }}</div>
              </el-card>
            </el-col>
          </el-row>
          <el-card class="tableCard" shadow="never">
            <el-table
              class="historyTable"
              :data="tableRows"
              stripe
              border
              style="width: 100%"
              empty-text="暂无数据"
            >
              <el-table-column prop="id" label="ID" width="70" />
              <el-table-column prop="start_time" label="起始时间" min-width="160" />
              <el-table-column prop="lon" label="经度" width="90" />
              <el-table-column prop="lat" label="纬度" width="90" />
              <el-table-column prop="vs" label="Vs" width="90" />
              <el-table-column prop="tau" label="Tau" width="90" />
              <el-table-column prop="u0" label="U0" width="90" />
              <el-table-column prop="essi_value" label="ESSI" width="100" />
              <el-table-column prop="transit_hours" label="传播时长(h)" width="120" />
              <el-table-column prop="arrival_time" label="到达时间" min-width="160" />
              <el-table-column prop="created_at" label="记录时间" min-width="160" />
              <el-table-column label="命中" width="80">
                <template #default="{ row }">
                  <span>{{ rowIsHit(row) ? '是' : '否' }}</span>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </template>
        <template v-else-if="activeMenu === 'announcement'">
          <el-card class="announceCard" shadow="never">
            <div class="announceHeader">
              <div class="announceTitle">系统公告管理</div>
              <div class="announceHint">编辑后点击下方按钮即可推送至前台首页</div>
            </div>
            <el-input
              v-model="announcementText"
              class="announceInput"
              type="textarea"
              :rows="5"
              placeholder="请输入要发布的系统公告内容..."
              resize="none"
            />
            <div class="announceActions">
              <el-button
                class="announceSaveBtn"
                :loading="savingAnnouncement"
                @click="saveAnnouncement"
              >
                保存发布
              </el-button>
            </div>
          </el-card>
        </template>
        <template v-else-if="activeMenu === 'users'">
          <el-card class="glassCard usersModuleCard" shadow="never">
            <div class="usersActionBar">
              <el-input
                v-model="userSearchKeyword"
                class="userSearchInput"
                clearable
                placeholder="搜索用户名"
                @keyup.enter="pulseUsersTableLoading"
              />
              <div class="usersActionRight">
                <el-button class="addAdminBtn" :icon="Plus" @click="handleAddAdmin">
                  新增管理员
                </el-button>
                <el-button class="batchExportBtn" :icon="Download" @click="handleBatchUserExport">
                  批量导出
                </el-button>
              </div>
            </div>
            <el-table
              v-loading="usersTableLoading"
              class="historyTable usersTable"
              :data="userTableRows"
              stripe
              border
              style="width: 100%"
              :element-loading-background="tablesLoadingBg"
            >
              <el-table-column prop="id" label="ID" width="90" />
              <el-table-column prop="username" label="用户名" width="120" />
              <el-table-column label="角色" min-width="150">
                <template #default="{ row }">
                  <el-tag v-if="row.role === '超级管理员'" type="warning" effect="dark" size="small">
                    {{ row.role }}
                  </el-tag>
                  <el-tag v-else type="info" effect="dark" size="small">{{ row.role }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="状态" width="110">
                <template #default="{ row }">
                  <el-tag v-if="row.status === '正常'" type="success" effect="plain" size="small">
                    {{ row.status }}
                  </el-tag>
                  <el-tag v-else type="danger" effect="plain" size="small">{{ row.status }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="createdAt" label="创建时间" min-width="170" />
              <el-table-column label="操作" width="200" fixed="right">
                <template #default="{ row }">
                  <el-button type="primary" size="small" :icon="Edit" @click="handleUserEdit(row)">
                    编辑
                  </el-button>
                  <el-button type="danger" size="small" :icon="CircleClose" @click="handleUserDisable(row)">
                    禁用
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
            <div class="tablePagerBar">
              <el-pagination
                v-model:current-page="userCurrentPage"
                layout="total, prev, pager, next"
                :total="45"
                :page-size="10"
                background
              />
            </div>
          </el-card>
        </template>
        <template v-else-if="activeMenu === 'logs'">
          <el-card class="glassCard logsFilterCard" shadow="never">
            <el-form :inline="true" class="logsFilterForm" label-width="72px">
              <el-form-item label="操作人">
                <el-input v-model="logOperatorFilter" class="logsOperatorInput" placeholder="请输入操作人" />
              </el-form-item>
              <el-form-item label="操作时间">
                <el-date-picker
                  v-model="logDateRange"
                  type="daterange"
                  range-separator="至"
                  start-placeholder="开始日期"
                  end-placeholder="结束日期"
                  class="logsRangePicker"
                />
              </el-form-item>
              <el-form-item class="logsFilterActions">
                <el-button type="primary" :icon="Search" @click="handleLogSearch">搜索</el-button>
                <el-button :icon="RefreshLeft" @click="handleLogReset">重置</el-button>
              </el-form-item>
            </el-form>
          </el-card>
          <el-card class="glassCard logsTableCard" shadow="never">
            <el-table
              v-loading="logsTableLoading"
              class="historyTable logsTable"
              :data="logTableRows"
              stripe
              border
              style="width: 100%"
              :element-loading-background="tablesLoadingBg"
            >
              <el-table-column prop="logId" label="日志ID" min-width="150" />
              <el-table-column prop="operator" label="操作人" width="110" />
              <el-table-column label="操作类型" min-width="150">
                <template #default="{ row }">
                  <span class="logActionTypeCell">{{ row.actionType }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="ip" label="IP地址" width="130" />
              <el-table-column prop="operatedAt" label="操作时间" min-width="170" />
              <el-table-column label="状态" width="100">
                <template #default="{ row }">
                  <el-tag v-if="row.result === '成功'" type="success" effect="dark" size="small">
                    成功
                  </el-tag>
                  <el-tag v-else type="danger" effect="dark" size="small">失败</el-tag>
                </template>
              </el-table-column>
            </el-table>
            <div class="tablePagerBar">
              <el-pagination
                v-model:current-page="logCurrentPage"
                layout="total, prev, pager, next"
                :total="128"
                :page-size="10"
                background
              />
            </div>
          </el-card>
        </template>
        <template v-else-if="activeMenu === 'export'">
          <el-row :gutter="16" class="exportSplitRow">
            <el-col :xs="24" :md="12">
              <el-card class="glassCard exportColCard" shadow="never">
                <div class="exportStatWrap">
                  <el-statistic
                    class="exportStatistic"
                    title="当前可导出数据"
                    :value="exportPredictionCount"
                    suffix="条"
                  />
                </div>
                <div class="exportSectionTitle">预测数据全量导出</div>
                <p class="exportSectionDesc">
                  将系统中的激波预测记录导出为 CSV
                  文件，用于离线归档分析、跨部门共享与长期合规留存，支持全量字段与历史批次一键打包。
                </p>
                <el-button class="exportGlowBtn" @click="handleExportPrediction">
                  <el-icon class="exportBtnIcon"><Download /></el-icon>
                  <span>导出预测数据</span>
                </el-button>
              </el-card>
            </el-col>
            <el-col :xs="24" :md="12">
              <el-card class="glassCard exportColCard" shadow="never">
                <div class="exportStatWrap">
                  <el-statistic
                    class="exportStatistic exportStatisticAlt"
                    title="当前可导出数据"
                    :value="exportLogsCount"
                    suffix="条"
                  />
                </div>
                <div class="exportSectionTitle">系统日志导出</div>
                <p class="exportSectionDesc">
                  将管理端关键操作轨迹与安全审计日志导出为结构化文件，便于风控复核、事故溯源与等保测评材料快速出具。
                </p>
                <el-button class="exportGlowBtn exportGlowBtnAlt" @click="handleExportLogs">
                  <el-icon class="exportBtnIcon"><Download /></el-icon>
                  <span>导出系统日志</span>
                </el-button>
              </el-card>
            </el-col>
          </el-row>
        </template>
        <template v-else-if="activeMenu === 'profile'">
          <div class="profileCenter">
            <el-card class="glassCard profileCard" shadow="never">
              <el-divider content-position="center" class="profileDivider">安全凭证</el-divider>
              <el-form
                ref="securityFormRef"
                :model="securityForm"
                :rules="securityRules"
                label-width="100px"
                class="securityForm"
              >
                <el-form-item label="原密码" prop="oldPassword">
                  <el-input
                    v-model="securityForm.oldPassword"
                    type="password"
                    show-password
                    :prefix-icon="Lock"
                    placeholder="请输入当前登录密码"
                  />
                </el-form-item>
                <el-form-item label="新密码" prop="newPassword">
                  <el-input
                    v-model="securityForm.newPassword"
                    type="password"
                    show-password
                    :prefix-icon="Key"
                    placeholder="请输入新密码"
                  />
                </el-form-item>
                <el-form-item label="确认新密码" prop="confirmPassword">
                  <el-input
                    v-model="securityForm.confirmPassword"
                    type="password"
                    show-password
                    :prefix-icon="Key"
                    placeholder="请再次输入新密码"
                  />
                </el-form-item>
                <el-form-item>
                  <el-button class="securitySubmitBtn" type="primary" @click="handleSecuritySubmit">
                    提交修改
                  </el-button>
                </el-form-item>
              </el-form>
            </el-card>
          </div>
        </template>
        </div>
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.dashOuter {
  min-height: 100vh;
}
.dark-theme.dashOuter {
  background: #050b14;
}

.dashOuter .headerToolbar {
  display: flex;
  align-items: center;
  gap: 14px;
}

.dark-theme.dashOuter .dashAside {
  background: #020408;
  border-right: 1px solid rgba(0, 242, 254, 0.12);
  display: flex;
  flex-direction: column;
}

.dark-theme.dashOuter .asideBrand {
  padding: 20px 16px;
  font-size: 1rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #e8f4ff;
  text-shadow: 0 0 14px rgba(0, 242, 254, 0.65);
  border-bottom: 1px solid rgba(0, 242, 254, 0.1);
}

.dark-theme.dashOuter .dashMenu {
  border-right: none;
  flex: 1;
}

.dark-theme.dashOuter .dashInner {
  flex-direction: column;
}

.dark-theme.dashOuter .dashHeader {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 0 18px;
  background: rgba(5, 11, 20, 0.92);
  border-bottom: 1px solid rgba(0, 242, 254, 0.1);
}

.dark-theme.dashOuter .logoutBtn {
  background: transparent;
  color: #9ab0c8;
  border: 1px solid rgba(0, 242, 254, 0.35);
}

.dark-theme.dashOuter .logoutBtn:hover {
  color: #00f2fe;
  border-color: #00f2fe;
  background: rgba(0, 242, 254, 0.08);
}

.dark-theme.dashOuter .dashMain {
  background: #050b14;
  padding: 16px 20px 20px;
  display: flex;
  flex-direction: column;
}

.dark-theme.dashOuter .mainBreadcrumbBar {
  flex-shrink: 0;
  margin-bottom: 12px;
}

.dark-theme.dashOuter .dashBreadcrumb :deep(.el-breadcrumb__inner) {
  color: #a8b4c8;
  font-weight: 500;
}

.dark-theme.dashOuter .dashBreadcrumb :deep(.el-breadcrumb__item:last-child .el-breadcrumb__inner) {
  color: #c5cedd;
}

.dark-theme.dashOuter .mainWorkspace {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.dark-theme.dashOuter .statRow {
  margin-bottom: 20px;
}

.dark-theme.dashOuter .statCard {
  background: rgba(16, 33, 65, 0.75);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(0, 242, 254, 0.25);
  color: #c8d8ec;
}

.dark-theme.dashOuter .statCard :deep(.el-card__body) {
  padding: 18px 20px;
}

.dark-theme.dashOuter .statLabel {
  font-size: 13px;
  color: #8aa4bc;
  margin-bottom: 8px;
}

.dark-theme.dashOuter .statValue {
  font-size: 1.75rem;
  font-weight: 700;
  color: #00f2fe;
  text-shadow: 0 0 12px rgba(0, 242, 254, 0.4);
}

.dark-theme.dashOuter .tableCard {
  background: rgba(16, 33, 65, 0.55);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(0, 242, 254, 0.2);
}

.dark-theme.dashOuter .tableCard :deep(.el-card__body) {
  padding: 12px;
}

.dark-theme.dashOuter .historyTable {
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: rgba(5, 11, 20, 0.35);
  --el-table-header-bg-color: rgba(12, 40, 80, 0.95);
  --el-table-row-hover-bg-color: rgba(0, 100, 140, 0.2);
}

.dark-theme.dashOuter .historyTable :deep(.el-table) {
  background: transparent;
  color: #c8d8ec;
}

.dark-theme.dashOuter .historyTable :deep(.el-table__inner-wrapper::before) {
  display: none;
}

.dark-theme.dashOuter .historyTable :deep(.el-table__header th) {
  background: rgba(12, 40, 80, 0.95) !important;
  color: #9ec8f0;
  font-weight: 600;
  border-color: rgba(0, 242, 254, 0.15) !important;
}

.dark-theme.dashOuter .historyTable :deep(.el-table__body td) {
  background: transparent !important;
  color: #b8c8dc;
  border-color: rgba(0, 242, 254, 0.12) !important;
}

.dark-theme.dashOuter .historyTable :deep(.el-table__body tr.el-table__row--striped td) {
  background: rgba(5, 11, 20, 0.45) !important;
}

.dark-theme.dashOuter .historyTable :deep(.el-table__border-left-patch) {
  background: rgba(0, 242, 254, 0.12);
}

.dark-theme.dashOuter .historyTable :deep(.el-table__border) {
  border-color: rgba(0, 242, 254, 0.12);
}

.dark-theme.dashOuter .historyTable :deep(.el-table__empty-text) {
  color: #6a8098;
}

.dark-theme.dashOuter .announceCard {
  background: rgba(16, 33, 65, 0.55);
  backdrop-filter: blur(14px);
  border: 1px solid rgba(0, 242, 254, 0.28);
  box-shadow:
    0 0 24px rgba(0, 242, 254, 0.12),
    inset 0 1px 0 rgba(255, 255, 255, 0.04);
}

.dark-theme.dashOuter .announceCard :deep(.el-card__body) {
  padding: 24px 26px;
}

.dark-theme.dashOuter .announceHeader {
  margin-bottom: 18px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.dark-theme.dashOuter .announceTitle {
  font-size: 1.1rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  color: #00f2fe;
  text-shadow: 0 0 14px rgba(0, 242, 254, 0.5);
}

.dark-theme.dashOuter .announceHint {
  font-size: 0.85rem;
  color: #8aa4bc;
}

.dark-theme.dashOuter .announceInput :deep(.el-textarea__inner) {
  background: rgba(5, 11, 20, 0.75);
  border: 1px solid rgba(0, 242, 254, 0.28);
  color: #d8e6f4;
  font-size: 0.95rem;
  line-height: 1.7;
  box-shadow: inset 0 0 16px rgba(0, 80, 140, 0.18);
  transition: border-color 0.2s, box-shadow 0.2s;
}

.dark-theme.dashOuter .announceInput :deep(.el-textarea__inner:focus) {
  border-color: #00f2fe;
  box-shadow:
    inset 0 0 18px rgba(0, 120, 180, 0.25),
    0 0 14px rgba(0, 242, 254, 0.35);
}

.dark-theme.dashOuter .announceActions {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.dark-theme.dashOuter .announceSaveBtn {
  height: 42px;
  padding: 0 30px;
  font-size: 0.95rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  border: none !important;
  color: #051018 !important;
  background: linear-gradient(90deg, #00c6ff 0%, #00f2fe 50%, #00e0ff 100%) !important;
  box-shadow:
    0 0 18px rgba(0, 242, 254, 0.6),
    0 0 36px rgba(0, 180, 255, 0.32),
    inset 0 1px 0 rgba(255, 255, 255, 0.4);
  transition: box-shadow 0.25s, transform 0.15s;
}

.dark-theme.dashOuter .announceSaveBtn:hover {
  box-shadow:
    0 0 26px rgba(0, 242, 254, 0.85),
    0 0 52px rgba(0, 200, 255, 0.45),
    inset 0 1px 0 rgba(255, 255, 255, 0.5);
  transform: translateY(-1px);
}

.dark-theme.dashOuter .glassCard {
  background: rgba(16, 33, 65, 0.8);
  backdrop-filter: blur(15px);
  border: 1px solid rgba(0, 242, 254, 0.22);
  box-shadow:
    0 0 20px rgba(0, 242, 254, 0.1),
    inset 0 1px 0 rgba(255, 255, 255, 0.04);
  color: #c8d8ec;
}

.dark-theme.dashOuter .glassCard :deep(.el-card__body) {
  padding: 20px 22px;
}

.dark-theme.dashOuter .usersModuleCard :deep(.el-card__body) {
  padding: 16px 18px 14px;
}

.dark-theme.dashOuter .usersActionBar {
  margin-bottom: 14px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.dark-theme.dashOuter .userSearchInput {
  width: 200px;
  max-width: 100%;
}

.dark-theme.dashOuter .userSearchInput :deep(.el-input__wrapper) {
  background: rgba(5, 11, 20, 0.72);
  border: 1px solid rgba(0, 242, 254, 0.22);
  box-shadow: none;
}

.dark-theme.dashOuter .userSearchInput :deep(.el-input__inner) {
  color: #e8f4ff;
}

.dark-theme.dashOuter .usersActionRight {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}

.dark-theme.dashOuter .batchExportBtn {
  height: 36px;
  font-weight: 600;
  letter-spacing: 0.04em;
  color: #00f2fe !important;
  background: rgba(0, 242, 254, 0.08) !important;
  border: 1px solid rgba(0, 242, 254, 0.45) !important;
}

.dark-theme.dashOuter .batchExportBtn:hover {
  background: rgba(0, 242, 254, 0.16) !important;
  border-color: #00f2fe !important;
}

.dark-theme.dashOuter .addAdminBtn {
  height: 36px;
  padding: 0 18px;
  font-weight: 700;
  letter-spacing: 0.04em;
  border: none !important;
  color: #051018 !important;
  background: linear-gradient(90deg, #00d4e8 0%, #00f2fe 45%, #00c8ff 100%) !important;
  box-shadow:
    0 0 14px rgba(0, 242, 254, 0.5),
    0 0 28px rgba(0, 200, 255, 0.22);
}

.dark-theme.dashOuter .addAdminBtn:hover {
  box-shadow:
    0 0 20px rgba(0, 242, 254, 0.7),
    0 0 36px rgba(0, 210, 255, 0.32);
}

.dark-theme.dashOuter .tablePagerBar {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
  align-items: center;
}

.dark-theme.dashOuter .tablePagerBar :deep(.el-pagination) {
  --el-pagination-text-color: #9ab0c8;
  --el-pagination-button-color: #c8d8ec;
  --el-pagination-hover-color: #00f2fe;
}

.dark-theme.dashOuter .tablePagerBar :deep(.el-pagination.is-background .btn-next),
.dark-theme.dashOuter .tablePagerBar :deep(.el-pagination.is-background .btn-prev),
.dark-theme.dashOuter .tablePagerBar :deep(.el-pagination.is-background .el-pager li) {
  background: rgba(5, 11, 20, 0.75);
  border: 1px solid rgba(0, 242, 254, 0.2);
}

.dark-theme.dashOuter .logsFilterCard :deep(.el-card__body) {
  padding: 14px 18px 6px;
}

.dark-theme.dashOuter .logsFilterForm :deep(.el-form-item) {
  margin-bottom: 10px;
  margin-right: 16px;
}

.dark-theme.dashOuter .logsFilterForm :deep(.el-form-item__label) {
  color: #9ab0c8;
}

.dark-theme.dashOuter .logsOperatorInput {
  width: 200px;
}

.dark-theme.dashOuter .logsOperatorInput :deep(.el-input__wrapper) {
  background: rgba(5, 11, 20, 0.72);
  border: 1px solid rgba(0, 242, 254, 0.22);
  box-shadow: none;
}

.dark-theme.dashOuter .logsOperatorInput :deep(.el-input__inner) {
  color: #e8f4ff;
}

.dark-theme.dashOuter .logsRangePicker {
  width: 260px;
}

.dark-theme.dashOuter .logsRangePicker :deep(.el-range-editor.el-input__wrapper) {
  background: rgba(5, 11, 20, 0.65);
  border: 1px solid rgba(0, 242, 254, 0.28);
  box-shadow: none;
}

.dark-theme.dashOuter .logsRangePicker :deep(.el-range-input) {
  color: #d8e6f4;
}

.dark-theme.dashOuter .logsFilterActions :deep(.el-form-item__content) {
  display: flex;
  gap: 8px;
}

.dark-theme.dashOuter .logsTableCard :deep(.el-card__body) {
  padding: 14px 16px 12px;
}

.dark-theme.dashOuter .logActionTypeCell {
  font-weight: 700;
  color: #e8f4ff;
  letter-spacing: 0.02em;
}

.dark-theme.dashOuter .usersTable :deep(.el-button + .el-button) {
  margin-left: 8px;
}

.dark-theme.dashOuter .exportSplitRow {
  width: 100%;
}

.dark-theme.dashOuter .exportColCard {
  height: 100%;
  min-height: 320px;
}

.dark-theme.dashOuter .exportColCard :deep(.el-card__body) {
  padding: 20px 22px 22px;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.dark-theme.dashOuter .exportStatWrap {
  margin-bottom: 16px;
  padding: 12px 14px;
  border-radius: 8px;
  background: rgba(5, 11, 20, 0.45);
  border: 1px solid rgba(0, 242, 254, 0.15);
}

.dark-theme.dashOuter .exportStatistic :deep(.el-statistic__head) {
  color: #9ab0c8;
  font-size: 13px;
  margin-bottom: 6px;
}

.dark-theme.dashOuter .exportStatistic :deep(.el-statistic__content) {
  color: #00f2fe;
  font-size: 1.85rem;
  font-weight: 800;
  text-shadow: 0 0 18px rgba(0, 242, 254, 0.35);
}

.dark-theme.dashOuter .exportStatistic :deep(.el-statistic__suffix) {
  color: #8aa4bc;
  font-size: 0.95rem;
  margin-left: 4px;
}

.dark-theme.dashOuter .exportStatisticAlt :deep(.el-statistic__content) {
  color: #5eead4;
  text-shadow: 0 0 16px rgba(94, 234, 212, 0.35);
}

.dark-theme.dashOuter .exportSectionTitle {
  font-size: 1.02rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  color: #00f2fe;
  text-shadow: 0 0 12px rgba(0, 242, 254, 0.45);
  margin-bottom: 10px;
}

.dark-theme.dashOuter .exportSectionDesc {
  margin: 0 0 18px;
  font-size: 0.88rem;
  line-height: 1.65;
  color: #9ab0c8;
  flex: 1;
}

.dark-theme.dashOuter .exportGlowBtn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  align-self: flex-start;
  min-height: 48px;
  padding: 0 32px;
  font-size: 0.95rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  border: none !important;
  color: #051018 !important;
  background: linear-gradient(92deg, #00c6ff 0%, #00f2fe 48%, #00d0ff 100%) !important;
  box-shadow:
    0 0 22px rgba(0, 242, 254, 0.65),
    0 0 48px rgba(0, 180, 255, 0.35),
    inset 0 1px 0 rgba(255, 255, 255, 0.45);
  transition: box-shadow 0.25s, transform 0.15s;
}

.dark-theme.dashOuter .exportGlowBtn:hover {
  box-shadow:
    0 0 30px rgba(0, 242, 254, 0.85),
    0 0 60px rgba(0, 200, 255, 0.45),
    inset 0 1px 0 rgba(255, 255, 255, 0.55);
  transform: translateY(-2px);
}

.dark-theme.dashOuter .exportGlowBtnAlt {
  background: linear-gradient(92deg, #00e0d8 0%, #00f2fe 50%, #00b8ff 100%) !important;
}

.dark-theme.dashOuter .exportBtnIcon {
  font-size: 1.25rem;
}

.dark-theme.dashOuter .profileCenter {
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding-top: 12px;
}

.dark-theme.dashOuter .profileCard {
  width: 100%;
  max-width: 420px;
}

.dark-theme.dashOuter .profileDivider {
  margin: 0 0 8px;
  border-color: rgba(0, 242, 254, 0.18);
}

.dark-theme.dashOuter .profileDivider :deep(.el-divider__text) {
  background: rgba(16, 33, 65, 0.95);
  color: #9ab0c8;
  font-size: 13px;
  letter-spacing: 0.12em;
}

.dark-theme.dashOuter .profileCard :deep(.el-card__body) {
  padding: 18px 26px 22px;
}

.dark-theme.dashOuter .securityForm {
  width: 100%;
}

.dark-theme.dashOuter .securityForm :deep(.el-form-item__label) {
  color: #9ab0c8;
}

.dark-theme.dashOuter .securityForm :deep(.el-input__wrapper) {
  background: rgba(5, 11, 20, 0.72);
  border: 1px solid rgba(0, 242, 254, 0.25);
  box-shadow: inset 0 0 12px rgba(0, 60, 100, 0.2);
}

.dark-theme.dashOuter .securityForm :deep(.el-input__inner) {
  color: #e8f4ff;
}

.dark-theme.dashOuter .securityForm :deep(.el-form-item__error) {
  color: #ff6b81;
  font-weight: 500;
}

.dark-theme.dashOuter .securitySubmitBtn {
  width: 100%;
  height: 42px;
  font-weight: 700;
  letter-spacing: 0.08em;
  border: none !important;
  color: #051018 !important;
  background: linear-gradient(90deg, #00c6ff 0%, #00f2fe 50%, #00e0ff 100%) !important;
  box-shadow:
    0 0 16px rgba(0, 242, 254, 0.5),
    inset 0 1px 0 rgba(255, 255, 255, 0.35);
}

.dark-theme.dashOuter .securitySubmitBtn:hover {
  box-shadow:
    0 0 24px rgba(0, 242, 254, 0.7),
    inset 0 1px 0 rgba(255, 255, 255, 0.45);
}

.light-theme.dashOuter {
  background: #f0f2f5;
}

.light-theme.dashOuter .dashAside {
  display: flex;
  flex-direction: column;
  background: #ffffff;
  border-right: 1px solid rgba(0, 0, 0, 0.06);
  box-shadow: 4px 0 24px rgba(0, 0, 0, 0.04);
}

.light-theme.dashOuter .dashMenu {
  border-right: none;
  flex: 1;
}

.light-theme.dashOuter .dashInner {
  flex-direction: column;
}

.light-theme.dashOuter .mainWorkspace {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.light-theme.dashOuter .statRow {
  margin-bottom: 20px;
}

.light-theme.dashOuter .asideBrand {
  color: #303133;
  text-shadow: none;
  border-bottom: 1px solid #ebeef5;
}

.light-theme.dashOuter .dashHeader {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  height: 56px;
  background: #ffffff;
  border-bottom: 1px solid #ebeef5;
  padding: 0 18px;
}

.light-theme.dashOuter .logoutBtn {
  color: #606266;
  border: 1px solid #dcdfe6;
  background: #ffffff;
}

.light-theme.dashOuter .logoutBtn:hover {
  color: #409eff;
  border-color: #c6e2ff;
  background: #ecf5ff;
}

.light-theme.dashOuter .dashMain {
  background: #f0f2f5;
  padding: 16px 20px 20px;
  display: flex;
  flex-direction: column;
}

.light-theme.dashOuter .dashBreadcrumb :deep(.el-breadcrumb__inner) {
  color: #606266;
  font-weight: 500;
}

.light-theme.dashOuter .dashBreadcrumb :deep(.el-breadcrumb__item:last-child .el-breadcrumb__inner) {
  color: #303133;
}

.light-theme.dashOuter .statCard {
  background: #ffffff;
  backdrop-filter: none;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  color: #303133;
}

.light-theme.dashOuter .statLabel {
  color: #606266;
}

.light-theme.dashOuter .statValue {
  color: #409eff;
  text-shadow: none;
}

.light-theme.dashOuter .tableCard {
  background: #ffffff;
  backdrop-filter: none;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
}

.light-theme.dashOuter .historyTable {
  --el-table-bg-color: #ffffff;
  --el-table-tr-bg-color: #ffffff;
  --el-table-header-bg-color: #fafafa;
  --el-table-row-hover-bg-color: #f5f7fa;
}

.light-theme.dashOuter .historyTable :deep(.el-table) {
  background: #ffffff;
  color: #303133;
}

.light-theme.dashOuter .historyTable :deep(.el-table__header th) {
  background: #fafafa !important;
  color: #303133;
  border-color: #ebeef5 !important;
}

.light-theme.dashOuter .historyTable :deep(.el-table__body td) {
  background: #ffffff !important;
  color: #303133;
  border-color: #ebeef5 !important;
}

.light-theme.dashOuter .historyTable :deep(.el-table__body tr.el-table__row--striped td) {
  background: #fafafa !important;
}

.light-theme.dashOuter .historyTable :deep(.el-table__border-left-patch) {
  background: #ebeef5;
}

.light-theme.dashOuter .historyTable :deep(.el-table__border) {
  border-color: #ebeef5;
}

.light-theme.dashOuter .historyTable :deep(.el-table__empty-text) {
  color: #909399;
}

.light-theme.dashOuter .announceCard {
  background: #ffffff;
  backdrop-filter: none;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
}

.light-theme.dashOuter .announceTitle {
  color: #409eff;
  text-shadow: none;
}

.light-theme.dashOuter .announceHint {
  color: #606266;
}

.light-theme.dashOuter .announceInput :deep(.el-textarea__inner) {
  background: #ffffff;
  border: 1px solid #dcdfe6;
  color: #303133;
  box-shadow: none;
}

.light-theme.dashOuter .announceInput :deep(.el-textarea__inner:focus) {
  border-color: #409eff;
  box-shadow: 0 0 0 1px rgba(64, 158, 255, 0.2);
}

.light-theme.dashOuter .glassCard {
  background: #ffffff;
  backdrop-filter: none;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  color: #303133;
}

.light-theme.dashOuter .glassCard :deep(.el-card__body) {
  color: #303133;
}

.light-theme.dashOuter .userSearchInput :deep(.el-input__wrapper) {
  background: #ffffff;
  border: 1px solid #dcdfe6;
}

.light-theme.dashOuter .userSearchInput :deep(.el-input__inner) {
  color: #303133;
}

.light-theme.dashOuter .batchExportBtn {
  color: #409eff !important;
  background: #ecf5ff !important;
  border: 1px solid #b3d8ff !important;
}

.light-theme.dashOuter .batchExportBtn:hover {
  background: #d9ecff !important;
  border-color: #409eff !important;
}

.light-theme.dashOuter .tablePagerBar :deep(.el-pagination) {
  --el-pagination-text-color: #606266;
  --el-pagination-button-color: #303133;
  --el-pagination-hover-color: #409eff;
}

.light-theme.dashOuter .tablePagerBar :deep(.el-pagination.is-background .btn-next),
.light-theme.dashOuter .tablePagerBar :deep(.el-pagination.is-background .btn-prev),
.light-theme.dashOuter .tablePagerBar :deep(.el-pagination.is-background .el-pager li) {
  background: #ffffff;
  border: 1px solid #dcdfe6;
}

.light-theme.dashOuter .logsFilterForm :deep(.el-form-item__label) {
  color: #606266;
}

.light-theme.dashOuter .logsOperatorInput :deep(.el-input__wrapper) {
  background: #ffffff;
  border: 1px solid #dcdfe6;
}

.light-theme.dashOuter .logsOperatorInput :deep(.el-input__inner) {
  color: #303133;
}

.light-theme.dashOuter .logsRangePicker :deep(.el-range-editor.el-input__wrapper) {
  background: #ffffff;
  border: 1px solid #dcdfe6;
}

.light-theme.dashOuter .logsRangePicker :deep(.el-range-input) {
  color: #303133;
}

.light-theme.dashOuter .logActionTypeCell {
  color: #303133;
}

.light-theme.dashOuter .exportStatWrap {
  background: #fafafa;
  border: 1px solid #ebeef5;
}

.light-theme.dashOuter .exportStatistic :deep(.el-statistic__head) {
  color: #606266;
}

.light-theme.dashOuter .exportStatistic :deep(.el-statistic__content) {
  color: #409eff;
  text-shadow: none;
}

.light-theme.dashOuter .exportStatistic :deep(.el-statistic__suffix) {
  color: #606266;
}

.light-theme.dashOuter .exportStatisticAlt :deep(.el-statistic__content) {
  color: #409eff;
  text-shadow: none;
}

.light-theme.dashOuter .exportSectionTitle {
  color: #409eff;
  text-shadow: none;
}

.light-theme.dashOuter .exportSectionDesc {
  color: #606266;
}

.light-theme.dashOuter .profileDivider {
  border-color: #ebeef5;
}

.light-theme.dashOuter .profileDivider :deep(.el-divider__text) {
  background: #ffffff;
  color: #606266;
}

.light-theme.dashOuter .securityForm :deep(.el-form-item__label) {
  color: #606266;
}

.light-theme.dashOuter .securityForm :deep(.el-input__wrapper) {
  background: #ffffff;
  border: 1px solid #dcdfe6;
  box-shadow: none;
}

.light-theme.dashOuter .securityForm :deep(.el-input__inner) {
  color: #303133;
}
</style>
