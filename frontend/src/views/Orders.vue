<template>
  <div class="orders">
    <div class="page-header">
      <h2>外包订单管理</h2>
      <el-button type="primary" @click="createDialogVisible = true" v-if="userStore.userInfo?.role === 'admin'">
        发布新需求
      </el-button>
    </div>

    <!-- Filter Tabs -->
    <el-tabs v-model="activeTab" @tab-click="handleTabClick">
      <el-tab-pane label="全部订单" name="all"></el-tab-pane>
      <el-tab-pane :label="userStore.userInfo?.role === 'technician' ? '接单大厅' : '待分配'" name="pending"></el-tab-pane>
      <el-tab-pane :label="userStore.userInfo?.role === 'technician' ? '我的接单' : '已分配'" name="assigned"></el-tab-pane>
      <el-tab-pane :label="userStore.userInfo?.role === 'technician' ? '历史订单' : '已结束'" name="completed"></el-tab-pane>
    </el-tabs>

    <el-table :data="paginatedOrders" style="width: 100%" v-loading="loading">
      <el-table-column prop="id" label="订单ID" width="80" />
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="type" label="类型" width="120">
        <template #default="scope">
          <el-tag>{{ typeMap[scope.row.type] || scope.row.type }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="scope">
          <el-tag :type="statusColorMap[scope.row.status]">{{ statusMap[scope.row.status] || scope.row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="budget" label="预算/佣金" width="120">
        <template #default="scope">
          <span v-if="scope.row.final_price">{{ scope.row.final_price }} 元</span>
          <span v-else-if="scope.row.budget">{{ scope.row.budget }} 元</span>
          <el-tag type="info" v-else>竞价中</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280">
        <template #default="scope">
          <!-- Admin actions -->
          <el-button size="small" type="primary" plain @click="handleViewBids(scope.row)" v-if="scope.row.status === 'pending' && userStore.userInfo?.role === 'admin'">
            查看报价/派单
          </el-button>
          <el-button size="small" type="warning" plain @click="handleEditCommission(scope.row)" v-if="scope.row.status === 'assigned' && userStore.userInfo?.role === 'admin'">
            修改佣金
          </el-button>
          <el-button size="small" type="danger" plain @click="handleCancelAssign(scope.row)" v-if="scope.row.status === 'assigned' && userStore.userInfo?.role === 'admin'">
            取消派发(换人)
          </el-button>
          <el-button size="small" type="success" plain @click="handleSettle(scope.row)" v-if="(scope.row.status === 'completed' || scope.row.status === 'assigned') && userStore.userInfo?.role === 'admin'">
            {{ scope.row.status === 'completed' ? '结清归档并评价' : '付款并完结' }}
          </el-button>
          <el-button size="small" type="danger" plain @click="handleCancel(scope.row)" v-if="(scope.row.status === 'draft' || scope.row.status === 'pending') && userStore.userInfo?.role === 'admin'">
            取消
          </el-button>

          <!-- Technician actions -->
          <el-button size="small" type="primary" @click="handleBid(scope.row)" v-if="scope.row.status === 'pending' && userStore.userInfo?.role === 'technician'">
            {{ scope.row.budget ? '立即抢单' : '参与报价' }}
          </el-button>
          <el-button size="small" type="info" plain @click="viewOrderDetails(scope.row)" v-if="userStore.userInfo?.role === 'technician'">
            查看详情(企微/附件)
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div style="display: flex; justify-content: flex-end; margin-top: 20px;">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        :total="filteredOrders.length"
      />
    </div>

    <!-- Create Order Dialog -->
    <el-dialog v-model="createDialogVisible" title="发布新需求" width="500px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="标题" required>
          <el-input v-model="createForm.title"></el-input>
        </el-form-item>
        <el-form-item label="描述" required>
          <el-input type="textarea" v-model="createForm.description"></el-input>
        </el-form-item>
        <el-form-item label="类型" required>
          <el-select v-model="createForm.type" style="width: 100%">
            <el-option label="普通作业" value="homework"></el-option>
            <el-option label="毕业论文" value="thesis"></el-option>
            <el-option label="商业外包" value="commercial"></el-option>
            <el-option label="硬件开发" value="hardware"></el-option>
            <el-option label="非计算机类" value="non_cs"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="难度" required>
          <el-select v-model="createForm.difficulty" style="width: 100%">
            <el-option label="简单" value="easy"></el-option>
            <el-option label="中等" value="medium"></el-option>
            <el-option label="困难" value="hard"></el-option>
            <el-option label="专家" value="expert"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="佣金预算">
          <el-input-number v-model="createForm.budget" :min="0" :precision="2" :step="10" placeholder="留空则技术人员自行报价" style="width: 100%"></el-input-number>
        </el-form-item>
        <el-form-item label="企微二维码">
          <div style="display: flex; align-items: center; gap: 10px;">
            <el-upload
              class="upload-demo"
              action="/api/orders/upload"
              :on-success="handleCreateUploadSuccess"
              :show-file-list="false"
              :headers="uploadHeaders"
            >
              <el-button type="primary" plain>上传二维码图片</el-button>
            </el-upload>
            <div v-if="createForm.wechat_qr_url">
              <el-image :src="createForm.wechat_qr_url" style="width: 60px; height: 60px; border-radius: 4px; border: 1px solid #ebeef5;" fit="cover" :preview-src-list="[createForm.wechat_qr_url]" />
            </div>
            <span v-else style="color: #909399; font-size: 12px;">未上传图片</span>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreate" :loading="createLoading">发布</el-button>
      </template>
    </el-dialog>

    <!-- View Bids Dialog -->
    <el-dialog v-model="bidsDialogVisible" title="技术人员报价列表">
      <el-table :data="quotes" v-loading="bidsLoading">
        <el-table-column label="技术员">
          <template #default="scope">
            {{ scope.row.technician?.user?.real_name || scope.row.technician?.user?.username || '未知' }}
          </template>
        </el-table-column>
        <el-table-column label="信誉分" sortable>
          <template #default="scope">
            {{ scope.row.technician?.credit_score ?? 0 }}
          </template>
        </el-table-column>
        <el-table-column prop="quote_price" label="报价(元)" sortable />
        <el-table-column label="操作">
          <template #default="scope">
            <el-button size="small" type="success" @click="confirmAssign(scope.row.technician_id)">确认分配给他</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- Technician Order Details Dialog -->
    <el-dialog v-model="detailsDialogVisible" title="订单详情">
      <div v-if="currentOrder">
        <p><strong>标题：</strong> {{ currentOrder.title }}</p>
        <p><strong>描述：</strong> {{ currentOrder.description }}</p>
        <p><strong>企微二维码：</strong></p>
        <div v-if="currentOrder.wechat_qr_url">
          <el-image :src="currentOrder.wechat_qr_url" style="width: 200px; height: 200px;" fit="contain" />
        </div>
        <p v-else>暂无提供</p>
        <div style="margin-top: 20px;" v-if="currentOrder.status === 'assigned' || currentOrder.status === 'completed'">
           <p style="margin-bottom: 10px;" v-if="userStore.userInfo?.role === 'technician'"><strong>您的收款码/附件：</strong></p>
           
           <div v-if="technicianReceiptUrl && userStore.userInfo?.role === 'technician'" style="display: flex; flex-direction: column; gap: 10px; align-items: flex-start; margin-bottom: 15px;">
             <el-image :src="technicianReceiptUrl" style="width: 150px; border: 1px solid #ebeef5; border-radius: 4px;" fit="contain" :preview-src-list="[technicianReceiptUrl]" />
             <span style="color: #67C23A; font-size: 12px;">已上传，您可以重新上传以覆盖</span>
           </div>
           
           <el-upload
            class="upload-demo"
            action="/api/orders/upload"
            :on-success="handleUploadSuccess"
            :show-file-list="false"
            :headers="uploadHeaders"
            v-if="userStore.userInfo?.role === 'technician'"
          >
            <el-button :type="technicianReceiptUrl ? 'warning' : 'primary'" plain>{{ technicianReceiptUrl ? '重新上传替换' : '上传收款码/附件' }}</el-button>
          </el-upload>
        </div>
        <div style="margin-top: 20px;" v-if="currentOrder.logs && currentOrder.logs.length">
          <p><strong>业务流转与凭证记录：</strong></p>
          <el-timeline style="margin-top: 10px;">
            <el-timeline-item
              v-for="log in currentOrder.logs"
              :key="log.id"
              :timestamp="new Date(log.created_at).toLocaleString()"
              :type="log.action === 'approved' ? 'success' : 'info'"
            >
              {{ log.action === 'submitted' ? '技术人员上传了收款码/凭证' : (log.action === 'approved' ? '管理员已完结订单并上传凭证' : log.action) }} 
              <div v-if="log.remark" style="margin-top: 5px;">
                <el-image v-if="log.remark.startsWith('/uploads/')" :src="log.remark" style="width: 100px; border: 1px solid #ebeef5; border-radius: 4px;" fit="contain" :preview-src-list="[log.remark]" />
                <span v-else style="color: #909399;">{{ log.remark }}</span>
              </div>
            </el-timeline-item>
          </el-timeline>
        </div>
      </div>
    </el-dialog>
    <!-- Settle Order Dialog -->
    <el-dialog v-model="settleDialogVisible" title="结清并归档订单" width="450px">
      <div v-if="settleTechnicianReceiptUrl" style="margin-bottom: 20px; padding: 15px; background-color: #f8f9fa; border-radius: 4px;">
        <p style="margin-top: 0; margin-bottom: 10px; font-weight: bold;">技术员提供的收款码/附件：</p>
        <el-image :src="settleTechnicianReceiptUrl" style="width: 150px; border: 1px solid #dcdfe6; border-radius: 4px;" fit="contain" :preview-src-list="[settleTechnicianReceiptUrl]" />
      </div>
      <div v-else style="margin-bottom: 20px; color: #E6A23C;">
        技术人员尚未上传收款码/附件，您仍可强行结清。
      </div>

      <p style="margin-bottom: 20px; padding-top: 10px; border-top: 1px solid #ebeef5;">这将会归档该订单，确认已结清款项？您可以上传您的付款凭证作为留存。</p>
      <el-upload
        class="upload-demo"
        action="/api/orders/upload"
        :on-success="handleSettleUploadSuccess"
        :show-file-list="false"
        :headers="uploadHeaders"
        drag
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          点击或拖拽图片到此处上传付款凭证 (可选)
        </div>
      </el-upload>
      <div v-if="settleProofUrl" style="margin-top: 15px; text-align: center;">
        <el-image :src="settleProofUrl" style="width: 150px; height: 150px; border: 1px solid #dcdfe6; border-radius: 4px;" fit="contain" :preview-src-list="[settleProofUrl]" />
        <p style="color: #67C23A; font-size: 12px; margin-top: 5px;">凭证已上传</p>
      </div>
      <template #footer>
        <el-button @click="settleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmSettle" :loading="settleLoading">确认结清</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import request from '../utils/request'
import { useUserStore } from '../store/user'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const userStore = useUserStore()
const orders = ref([])
const loading = ref(false)

const activeTab = ref('all')

const createDialogVisible = ref(false)
const createLoading = ref(false)
const createForm = ref({
  title: '', description: '', type: 'homework', difficulty: 'medium', budget: null, wechat_qr_url: ''
})

const bidsDialogVisible = ref(false)
const bidsLoading = ref(false)
const quotes = ref([])
const currentAssignOrder = ref(null)

const detailsDialogVisible = ref(false)
const currentOrder = ref(null)

const statusMap = {
  draft: '草稿', pending: '待分配', assigned: '已分配',
  in_progress: '进行中', submitted: '已提交', completed: '已完成', cancelled: '已取消'
}
const statusColorMap = {
  draft: 'info', pending: 'warning', assigned: 'primary',
  in_progress: 'primary', submitted: 'success', completed: 'success', cancelled: 'danger'
}
const typeMap = {
  homework: '普通作业', thesis: '毕业论文', commercial: '商业外包',
  hardware: '硬件开发', non_cs: '非计算机类'
}

const technicianReceiptUrl = computed(() => {
  if (!currentOrder.value || !currentOrder.value.logs) return null
  const submitLogs = currentOrder.value.logs.filter(l => l.action === 'submitted')
  if (submitLogs.length === 0) return null
  const latestLog = submitLogs.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())[0]
  return latestLog.remark
})

const settleTechnicianReceiptUrl = computed(() => {
  if (!currentSettleOrder.value || !currentSettleOrder.value.logs) return null
  const submitLogs = currentSettleOrder.value.logs.filter(l => l.action === 'submitted')
  if (submitLogs.length === 0) return null
  const latestLog = submitLogs.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())[0]
  return latestLog.remark
})

const filteredOrders = computed(() => {
  if (activeTab.value === 'all') return orders.value
  return orders.value.filter(o => o.status === activeTab.value)
})

const currentPage = ref(1)
const pageSize = ref(10)

const paginatedOrders = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredOrders.value.slice(start, end)
})

const handleTabClick = () => {
  currentPage.value = 1
}

const fetchOrders = async () => {
  loading.value = true
  try {
    const res = await request.get('/orders/?limit=1000')
    orders.value = res
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

const submitCreate = async () => {
  createLoading.value = true
  try {
    await request.post('/orders/', createForm.value)
    ElMessage.success('发布成功')
    createDialogVisible.value = false
    createForm.value = { title: '', description: '', type: 'homework', difficulty: 'medium', budget: null, wechat_qr_url: '' }
    fetchOrders()
  } catch (error) {
    console.error(error)
  } finally {
    createLoading.value = false
  }
}

const handleViewBids = async (row) => {
  currentAssignOrder.value = row
  bidsDialogVisible.value = true
  bidsLoading.value = true
  try {
    const res = await request.get(`/orders/${row.id}/quotes`)
    quotes.value = res
  } catch (error) {
    console.error(error)
  } finally {
    bidsLoading.value = false
  }
}

const confirmAssign = async (techId) => {
  try {
    await request.post(`/orders/${currentAssignOrder.value.id}/assign`, null, {
      params: { technician_id: techId, version: currentAssignOrder.value.version }
    })
    ElMessage.success('派单成功')
    bidsDialogVisible.value = false
    fetchOrders()
  } catch (error) {
    console.error(error)
  }
}

const handleEditCommission = async (row) => {
  try {
    const { value: newPrice } = await ElMessageBox.prompt('请输入新的佣金金额', '修改佣金', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      inputValue: row.final_price || row.budget || 0,
      inputPattern: /^\d+(\.\d{1,2})?$/,
      inputErrorMessage: '请输入正确的金额'
    })
    
    await request.put(`/orders/${row.id}/commission`, null, {
      params: { final_price: newPrice }
    })
    ElMessage.success('佣金修改成功')
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') console.error(error)
  }
}

const handleBid = async (row) => {
  try {
    let price = row.budget
    if (!price) {
      const { value } = await ElMessageBox.prompt('该订单暂无固定佣金，请输入您的报价', '参与报价', {
        confirmButtonText: '提交报价',
        cancelButtonText: '取消',
        inputPattern: /^\d+(\.\d{1,2})?$/,
        inputErrorMessage: '请输入正确的金额'
      })
      price = value
    }
    await request.post(`/orders/${row.id}/quote`, null, {
      params: { quote_price: price }
    })
    ElMessage.success('报价/抢单成功！')
  } catch (error) {
    if (error !== 'cancel') console.error(error)
  }
}

const viewOrderDetails = (row) => {
  currentOrder.value = row
  detailsDialogVisible.value = true
}

const uploadHeaders = computed(() => {
  return { Authorization: 'Bearer ' + localStorage.getItem('token') }
})

const handleCreateUploadSuccess = (response) => {
  if (response && response.url) {
    createForm.value.wechat_qr_url = response.url
    ElMessage.success('上传成功')
  } else {
    ElMessage.error('上传失败')
  }
}

const handleUploadSuccess = async (response) => {
  if (response && response.url) {
    try {
      await request.post(`/orders/${currentOrder.value.id}/submit-receipt`, { receipt_url: response.url })
      ElMessage.success('收款码/附件上传成功！已记录。')
      await fetchOrders()
      // Update the currentOrder reference to reflect new logs
      const updatedOrder = orders.value.find(o => o.id === currentOrder.value.id)
      if (updatedOrder) {
        currentOrder.value = updatedOrder
      }
    } catch (error) {
      console.error(error)
    }
  } else {
    ElMessage.error('上传失败')
  }
}

const handleCancelAssign = async (row) => {
  ElMessageBox.confirm('这将会取消此人的派单，订单将回到待分配状态，确认操作？', '提示', { type: 'warning' })
    .then(async () => {
      try {
        await request.post(`/orders/${row.id}/cancel-assignment`)
        ElMessage.success('已取消派单')
        fetchOrders()
      } catch (error) {
        console.error(error)
      }
    })
    .catch(() => {})
}

const settleDialogVisible = ref(false)
const settleLoading = ref(false)
const currentSettleOrder = ref(null)
const settleProofUrl = ref('')

const handleSettle = (row) => {
  if (row.status === 'completed') {
    ElMessage.success('该订单已结清并归档')
    return
  }
  currentSettleOrder.value = row
  settleProofUrl.value = ''
  settleDialogVisible.value = true
}

const handleSettleUploadSuccess = (response) => {
  if (response && response.url) {
    settleProofUrl.value = response.url
    ElMessage.success('凭证上传成功')
  } else {
    ElMessage.error('上传失败')
  }
}

const confirmSettle = async () => {
  settleLoading.value = true
  try {
    await request.post(`/orders/${currentSettleOrder.value.id}/settle`, { proof_url: settleProofUrl.value })
    ElMessage.success('订单已结清并归档')
    settleDialogVisible.value = false
    fetchOrders()
  } catch (error) {
    console.error(error)
  } finally {
    settleLoading.value = false
  }
}

const handleCancel = async (row) => {
  try {
    await ElMessageBox.confirm('确定要取消该订单吗?', '提示', { type: 'warning' })
    await request.post(`/orders/${row.id}/cancel?version=${row.version}`)
    ElMessage.success('订单已取消')
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(error)
    }
  }
}

watch(() => route.query.status, (newStatus) => {
  if (newStatus && ['pending', 'assigned', 'completed'].includes(newStatus)) {
    activeTab.value = newStatus
  }
}, { immediate: true })

onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.page-header h2 {
  margin: 0;
  color: #333;
}
</style>
