<template>
  <div class="order-detail card">
    <div v-if="loading" class="loading-state">
      <el-skeleton :rows="10" animated />
    </div>
    
    <template v-else-if="order">
      <div class="order-header">
        <div class="status-info">
          <el-icon :size="48" :class="order.status">
            <Timer v-if="order.status === 'pending'" />
            <Van v-else-if="order.status === 'paid'" />
            <Bicycle v-else-if="order.status === 'shipped'" />
            <CircleCheckFilled v-else-if="order.status === 'completed'" />
            <CircleCloseFilled v-else />
          </el-icon>
          <div>
            <h2>{{ order.status_text }}</h2>
            <p v-if="order.status === 'pending'">请在30分钟内完成支付</p>
            <p v-else-if="order.status === 'paid'">商家正在准备发货</p>
            <p v-else-if="order.status === 'shipped'">快递正在运送中</p>
          </div>
        </div>
        
        <div class="actions">
          <template v-if="order.status === 'pending'">
            <el-button type="danger" @click="handlePay">去支付</el-button>
            <el-button @click="handleCancel">取消订单</el-button>
          </template>
          <template v-else-if="order.status === 'shipped'">
            <el-button type="primary" @click="handleConfirm">确认收货</el-button>
          </template>
        </div>
      </div>
      
      <el-divider />
      
      <div class="info-section">
        <h3>订单信息</h3>
        <div class="info-grid">
          <div class="info-item">
            <span class="label">订单编号</span>
            <span class="value">{{ order.order_no }}</span>
          </div>
          <div class="info-item">
            <span class="label">创建时间</span>
            <span class="value">{{ formatDate(order.created_at) }}</span>
          </div>
          <div v-if="order.paid_at" class="info-item">
            <span class="label">支付时间</span>
            <span class="value">{{ formatDate(order.paid_at) }}</span>
          </div>
          <div v-if="order.shipped_at" class="info-item">
            <span class="label">发货时间</span>
            <span class="value">{{ formatDate(order.shipped_at) }}</span>
          </div>
          <div v-if="order.shipping_no" class="info-item">
            <span class="label">物流单号</span>
            <span class="value">{{ order.shipping_no }}</span>
          </div>
        </div>
      </div>
      
      <el-divider />
      
      <div class="info-section">
        <h3>收货信息</h3>
        <div class="address-info">
          <p><strong>{{ order.address.name }}</strong> {{ order.address.phone }}</p>
          <p>{{ order.address.province }} {{ order.address.city }} {{ order.address.district }} {{ order.address.detail }}</p>
        </div>
      </div>
      
      <el-divider />
      
      <div class="info-section">
        <h3>商品清单</h3>
        <div class="product-list">
          <div v-for="item in order.items" :key="item.id" class="product-item">
            <img :src="item.product_image || 'https://picsum.photos/seed/default/80/80'" class="product-image" />
            <div class="product-info">
              <h4>{{ item.product_name }}</h4>
              <p v-if="item.spec_name" class="spec">{{ item.spec_name }}</p>
            </div>
            <div class="product-price">¥{{ item.price.toFixed(2) }}</div>
            <div class="product-quantity">x{{ item.quantity }}</div>
            <div class="product-subtotal">¥{{ item.subtotal.toFixed(2) }}</div>
          </div>
        </div>
      </div>
      
      <div class="order-summary">
        <div class="summary-row">
          <span>商品金额</span>
          <span>¥{{ order.total_amount.toFixed(2) }}</span>
        </div>
        <div class="summary-row">
          <span>运费</span>
          <span>¥{{ order.freight.toFixed(2) }}</span>
        </div>
        <div class="summary-row total">
          <span>实付款</span>
          <span class="amount">¥{{ (order.total_amount + order.freight).toFixed(2) }}</span>
        </div>
      </div>
    </template>
    
    <div v-else class="empty-state">
      <el-icon><WarningFilled /></el-icon>
      <p>订单不存在</p>
      <el-button type="primary" @click="$router.push({ name: 'UserOrders' })">返回订单列表</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { orderApi } from '@/api/order'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const order = ref(null)

onMounted(async () => {
  await fetchOrder()
})

async function fetchOrder() {
  loading.value = true
  try {
    const id = route.params.id
    order.value = await orderApi.getOrder(id)
  } catch (error) {
    console.error('Failed to fetch order:', error)
    order.value = null
  } finally {
    loading.value = false
  }
}

function formatDate(dateStr) {
  return new Date(dateStr).toLocaleString('zh-CN')
}

function handlePay() {
  router.push({ name: 'Pay', params: { orderId: order.value.id } })
}

async function handleCancel() {
  try {
    await ElMessageBox.confirm('确定要取消此订单吗？', '取消订单', {
      type: 'warning'
    })
    
    await orderApi.cancelOrder(order.value.id)
    ElMessage.success('订单已取消')
    await fetchOrder()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取消失败')
    }
  }
}

async function handleConfirm() {
  try {
    await ElMessageBox.confirm('确认已收到商品？', '确认收货', {
      type: 'warning'
    })
    
    await orderApi.confirmOrder(order.value.id)
    ElMessage.success('已确认收货')
    await fetchOrder()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.order-detail {
  .loading-state {
    padding: 40px;
  }
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  
  .status-info {
    display: flex;
    align-items: center;
    gap: 16px;
    
    .el-icon {
      &.pending { color: #e6a23c; }
      &.paid { color: #409eff; }
      &.shipped { color: #67c23a; }
      &.completed { color: #67c23a; }
      &.cancelled { color: #909399; }
    }
    
    h2 {
      font-size: 20px;
      margin-bottom: 4px;
    }
    
    p {
      color: #909399;
      font-size: 14px;
    }
  }
}

.info-section {
  h3 {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 16px;
  }
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  
  .info-item {
    .label {
      color: #909399;
      margin-right: 12px;
    }
  }
}

.address-info {
  p {
    line-height: 1.8;
    color: #606266;
  }
}

.product-list {
  .product-item {
    display: flex;
    align-items: center;
    padding: 16px 0;
    border-bottom: 1px solid #ebeef5;
    
    &:last-child {
      border-bottom: none;
    }
    
    .product-image {
      width: 80px;
      height: 80px;
      object-fit: cover;
      border-radius: 4px;
    }
    
    .product-info {
      flex: 1;
      margin-left: 16px;
      
      h4 {
        font-size: 14px;
        margin-bottom: 8px;
      }
      
      .spec {
        font-size: 12px;
        color: #909399;
      }
    }
    
    .product-price,
    .product-quantity,
    .product-subtotal {
      width: 100px;
      text-align: center;
    }
    
    .product-quantity {
      color: #909399;
    }
    
    .product-subtotal {
      font-weight: 600;
      color: #f56c6c;
    }
  }
}

.order-summary {
  margin-top: 20px;
  text-align: right;
  
  .summary-row {
    margin-bottom: 8px;
    
    span:first-child {
      color: #909399;
      margin-right: 24px;
    }
    
    &.total {
      margin-top: 16px;
      padding-top: 16px;
      border-top: 1px solid #ebeef5;
      
      .amount {
        font-size: 24px;
        font-weight: 600;
        color: #f56c6c;
      }
    }
  }
}
</style>
