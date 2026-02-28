<template>
  <div class="orders-page">
    <div class="page-header">
      <h1 class="page-title">订单管理</h1>
    </div>
    
    <div class="filter-bar">
      <el-input
        v-model="keyword"
        placeholder="搜索订单号"
        clearable
        style="width: 200px"
        @change="handleSearch"
      />
      <el-select v-model="status" placeholder="订单状态" clearable @change="handleSearch">
        <el-option label="待支付" value="pending" />
        <el-option label="待发货" value="paid" />
        <el-option label="待收货" value="shipped" />
        <el-option label="已完成" value="completed" />
        <el-option label="已取消" value="cancelled" />
      </el-select>
    </div>
    
    <el-table :data="orders" v-loading="loading" stripe>
      <el-table-column prop="order_no" label="订单编号" width="200" />
      <el-table-column label="商品" min-width="200">
        <template #default="{ row }">
          <div class="order-product">
            <img :src="row.first_item_image || 'https://picsum.photos/seed/default/40/40'" />
            <span>共 {{ row.item_count }} 件商品</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="金额" width="120">
        <template #default="{ row }">
          <span class="price">¥{{ row.total_amount.toFixed(2) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">
            {{ row.status_text }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="下单时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button text @click="handleViewDetail(row)">详情</el-button>
          <el-button
            v-if="row.status === 'paid'"
            text
            type="primary"
            @click="handleShip(row)"
          >
            发货
          </el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <div v-if="totalPages > 1" class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        @current-change="fetchOrders"
      />
    </div>
    
    <!-- Ship dialog -->
    <el-dialog v-model="shipDialogVisible" title="发货" width="400px">
      <el-form :model="shipForm" label-width="80px">
        <el-form-item label="物流单号">
          <el-input v-model="shipForm.shipping_no" placeholder="请输入物流单号" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="shipDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="shipping" @click="confirmShip">确认发货</el-button>
      </template>
    </el-dialog>
    
    <!-- Detail dialog -->
    <el-dialog v-model="detailDialogVisible" title="订单详情" width="600px">
      <div v-if="selectedOrder" class="order-detail">
        <div class="detail-section">
          <h4>订单信息</h4>
          <p>订单编号：{{ selectedOrder.order_no }}</p>
          <p>订单状态：{{ selectedOrder.status_text }}</p>
          <p>下单时间：{{ formatDate(selectedOrder.created_at) }}</p>
        </div>
        <div class="detail-section">
          <h4>收货信息</h4>
          <p>{{ selectedOrder.address?.name }} {{ selectedOrder.address?.phone }}</p>
          <p>{{ selectedOrder.address?.province }} {{ selectedOrder.address?.city }} {{ selectedOrder.address?.district }} {{ selectedOrder.address?.detail }}</p>
        </div>
        <div class="detail-section">
          <h4>商品清单</h4>
          <div v-for="item in selectedOrder.items" :key="item.id" class="product-item">
            <img :src="item.product_image || 'https://picsum.photos/seed/default/50/50'" />
            <div class="info">
              <p>{{ item.product_name }}</p>
              <p class="spec">{{ item.spec_name }}</p>
            </div>
            <span class="price">¥{{ item.price.toFixed(2) }} x {{ item.quantity }}</span>
          </div>
        </div>
        <div class="detail-section total">
          <span>订单总额：</span>
          <span class="amount">¥{{ selectedOrder.total_amount.toFixed(2) }}</span>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/admin'
import { orderApi } from '@/api/order'

const loading = ref(false)
const orders = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const status = ref('')

const shipDialogVisible = ref(false)
const shipForm = ref({ shipping_no: '' })
const shippingOrderId = ref(null)
const shipping = ref(false)

const detailDialogVisible = ref(false)
const selectedOrder = ref(null)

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
    if (keyword.value) params.keyword = keyword.value
    if (status.value) params.status = status.value
    
    const data = await adminApi.getOrders(params)
    orders.value = data.items
    total.value = data.total
  } catch (error) {
    console.error('Failed to fetch orders:', error)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  fetchOrders()
}

function getStatusType(status) {
  const map = {
    pending: 'warning',
    paid: 'primary',
    shipped: 'success',
    completed: 'info',
    cancelled: 'info'
  }
  return map[status] || 'info'
}

function formatDate(dateStr) {
  return new Date(dateStr).toLocaleString('zh-CN')
}

async function handleViewDetail(order) {
  try {
    selectedOrder.value = await orderApi.getOrder(order.id)
    detailDialogVisible.value = true
  } catch (error) {
    ElMessage.error('获取订单详情失败')
  }
}

function handleShip(order) {
  shippingOrderId.value = order.id
  shipForm.value = { shipping_no: '' }
  shipDialogVisible.value = true
}

async function confirmShip() {
  if (!shipForm.value.shipping_no) {
    ElMessage.warning('请输入物流单号')
    return
  }
  
  shipping.value = true
  try {
    await adminApi.shipOrder(shippingOrderId.value, shipForm.value)
    ElMessage.success('发货成功')
    shipDialogVisible.value = false
    await fetchOrders()
  } catch (error) {
    ElMessage.error('发货失败')
  } finally {
    shipping.value = false
  }
}
</script>

<style lang="scss" scoped>
.orders-page {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

.page-header {
  margin-bottom: 20px;
  
  .page-title {
    margin: 0;
  }
}

.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.order-product {
  display: flex;
  align-items: center;
  gap: 8px;
  
  img {
    width: 40px;
    height: 40px;
    object-fit: cover;
    border-radius: 4px;
  }
}

.price {
  color: #f56c6c;
  font-weight: 600;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.order-detail {
  .detail-section {
    margin-bottom: 20px;
    
    h4 {
      font-size: 14px;
      color: #909399;
      margin-bottom: 12px;
    }
    
    p {
      line-height: 1.8;
    }
    
    &.total {
      text-align: right;
      padding-top: 16px;
      border-top: 1px solid #ebeef5;
      
      .amount {
        font-size: 20px;
        font-weight: 600;
        color: #f56c6c;
      }
    }
  }
  
  .product-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 0;
    border-bottom: 1px dashed #ebeef5;
    
    img {
      width: 50px;
      height: 50px;
      object-fit: cover;
      border-radius: 4px;
    }
    
    .info {
      flex: 1;
      
      .spec {
        font-size: 12px;
        color: #909399;
      }
    }
    
    .price {
      color: #606266;
    }
  }
}
</style>
