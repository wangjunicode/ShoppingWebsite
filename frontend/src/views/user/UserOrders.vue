<template>
  <div class="user-orders card">
    <h2 class="section-title">我的订单</h2>
    
    <el-tabs v-model="activeStatus" @tab-change="handleStatusChange">
      <el-tab-pane label="全部订单" name="" />
      <el-tab-pane label="待支付" name="pending" />
      <el-tab-pane label="待发货" name="paid" />
      <el-tab-pane label="待收货" name="shipped" />
      <el-tab-pane label="已完成" name="completed" />
    </el-tabs>
    
    <div v-loading="loading">
      <div v-if="orders.length === 0" class="empty-state">
        <el-icon><Document /></el-icon>
        <p>暂无订单</p>
      </div>
      
      <div v-else class="order-list">
        <div v-for="order in orders" :key="order.id" class="order-item">
          <div class="order-header">
            <span class="order-no">订单编号：{{ order.order_no }}</span>
            <span class="order-time">{{ formatDate(order.created_at) }}</span>
            <span :class="['order-status', order.status]">{{ order.status_text }}</span>
          </div>
          
          <div class="order-body" @click="goToDetail(order.id)">
            <div class="order-image">
              <img :src="order.first_item_image || 'https://picsum.photos/seed/default/80/80'" />
              <span v-if="order.item_count > 1" class="more">+{{ order.item_count - 1 }}</span>
            </div>
            <div class="order-info">
              <p class="count">共 {{ order.item_count }} 件商品</p>
            </div>
            <div class="order-amount">
              <span class="label">实付款：</span>
              <span class="amount">¥{{ order.total_amount.toFixed(2) }}</span>
            </div>
          </div>
          
          <div class="order-footer">
            <template v-if="order.status === 'pending'">
              <el-button type="danger" @click="handlePay(order.id)">去支付</el-button>
              <el-button @click="handleCancel(order.id)">取消订单</el-button>
            </template>
            <template v-else-if="order.status === 'paid'">
              <el-button @click="handleCancel(order.id)">取消订单</el-button>
            </template>
            <template v-else-if="order.status === 'shipped'">
              <el-button type="primary" @click="handleConfirm(order.id)">确认收货</el-button>
            </template>
            <el-button text @click="goToDetail(order.id)">订单详情</el-button>
          </div>
        </div>
      </div>
      
      <div v-if="totalPages > 1" class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="fetchOrders"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { orderApi } from '@/api/order'

const router = useRouter()

const loading = ref(false)
const orders = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const activeStatus = ref('')

const totalPages = computed(() => Math.ceil(total.value / pageSize.value))

onMounted(() => {
  fetchOrders()
})

async function fetchOrders() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    if (activeStatus.value) {
      params.status = activeStatus.value
    }
    
    const data = await orderApi.getOrders(params)
    orders.value = data.items
    total.value = data.total
  } catch (error) {
    console.error('Failed to fetch orders:', error)
  } finally {
    loading.value = false
  }
}

function handleStatusChange() {
  currentPage.value = 1
  fetchOrders()
}

function formatDate(dateStr) {
  return new Date(dateStr).toLocaleString('zh-CN')
}

function goToDetail(id) {
  router.push({ name: 'OrderDetail', params: { id } })
}

function handlePay(id) {
  router.push({ name: 'Pay', params: { orderId: id } })
}

async function handleCancel(id) {
  try {
    await ElMessageBox.confirm('确定要取消此订单吗？', '取消订单', {
      type: 'warning'
    })
    
    await orderApi.cancelOrder(id)
    ElMessage.success('订单已取消')
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取消失败')
    }
  }
}

async function handleConfirm(id) {
  try {
    await ElMessageBox.confirm('确认已收到商品？', '确认收货', {
      type: 'warning'
    })
    
    await orderApi.confirmOrder(id)
    ElMessage.success('已确认收货')
    fetchOrders()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.user-orders {
  .section-title {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 20px;
  }
}

.order-list {
  .order-item {
    border: 1px solid #ebeef5;
    border-radius: 8px;
    margin-bottom: 16px;
    overflow: hidden;
  }
  
  .order-header {
    display: flex;
    align-items: center;
    padding: 12px 16px;
    background: #f5f7fa;
    font-size: 13px;
    
    .order-no {
      color: #606266;
    }
    
    .order-time {
      margin-left: 24px;
      color: #909399;
    }
    
    .order-status {
      margin-left: auto;
      font-weight: 500;
      
      &.pending { color: #e6a23c; }
      &.paid { color: #409eff; }
      &.shipped { color: #67c23a; }
      &.completed { color: #909399; }
      &.cancelled { color: #909399; }
    }
  }
  
  .order-body {
    display: flex;
    align-items: center;
    padding: 16px;
    cursor: pointer;
    
    &:hover {
      background: #fafafa;
    }
    
    .order-image {
      position: relative;
      
      img {
        width: 80px;
        height: 80px;
        object-fit: cover;
        border-radius: 4px;
      }
      
      .more {
        position: absolute;
        right: 4px;
        bottom: 4px;
        background: rgba(0, 0, 0, 0.6);
        color: #fff;
        font-size: 12px;
        padding: 2px 6px;
        border-radius: 4px;
      }
    }
    
    .order-info {
      flex: 1;
      margin-left: 16px;
      
      .count {
        color: #606266;
      }
    }
    
    .order-amount {
      text-align: right;
      
      .label {
        color: #909399;
        font-size: 13px;
      }
      
      .amount {
        font-size: 18px;
        font-weight: 600;
        color: #f56c6c;
      }
    }
  }
  
  .order-footer {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    padding: 12px 16px;
    border-top: 1px solid #ebeef5;
    gap: 8px;
  }
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
