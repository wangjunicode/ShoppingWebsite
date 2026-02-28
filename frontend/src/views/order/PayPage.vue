<template>
  <div class="pay-page">
    <div class="container">
      <div class="pay-card card">
        <div v-if="loading" class="loading-state">
          <el-skeleton :rows="5" animated />
        </div>
        
        <template v-else-if="order">
          <div class="pay-header">
            <el-icon class="icon" :class="{ success: paid }">
              <CircleCheckFilled v-if="paid" />
              <Timer v-else />
            </el-icon>
            <h2>{{ paid ? '支付成功' : '等待支付' }}</h2>
            <p v-if="!paid" class="tips">请在 30 分钟内完成支付，超时订单将自动取消</p>
          </div>
          
          <div class="order-info">
            <div class="info-row">
              <span class="label">订单编号</span>
              <span class="value">{{ order.order_no }}</span>
            </div>
            <div class="info-row">
              <span class="label">订单金额</span>
              <span class="value amount">¥{{ order.total_amount.toFixed(2) }}</span>
            </div>
          </div>
          
          <div v-if="!paid" class="pay-actions">
            <h3>选择支付方式</h3>
            <div class="pay-methods">
              <div class="pay-method active">
                <el-icon><CreditCard /></el-icon>
                <span>模拟支付</span>
              </div>
            </div>
            
            <el-button
              type="danger"
              size="large"
              :loading="paying"
              @click="handlePay"
            >
              确认支付 ¥{{ order.total_amount.toFixed(2) }}
            </el-button>
            
            <el-button text @click="handleCancel">取消订单</el-button>
          </div>
          
          <div v-else class="success-actions">
            <el-button type="primary" @click="$router.push({ name: 'OrderDetail', params: { id: order.id } })">
              查看订单
            </el-button>
            <el-button @click="$router.push({ name: 'Home' })">返回首页</el-button>
          </div>
        </template>
        
        <div v-else class="error-state">
          <el-icon><WarningFilled /></el-icon>
          <p>订单不存在</p>
          <el-button type="primary" @click="$router.push({ name: 'Home' })">返回首页</el-button>
        </div>
      </div>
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
const paid = ref(false)
const paying = ref(false)

onMounted(async () => {
  await fetchOrder()
})

async function fetchOrder() {
  loading.value = true
  try {
    const orderId = route.params.orderId
    order.value = await orderApi.getOrder(orderId)
    paid.value = order.value.status !== 'pending'
  } catch (error) {
    console.error('Failed to fetch order:', error)
    order.value = null
  } finally {
    loading.value = false
  }
}

async function handlePay() {
  paying.value = true
  try {
    const result = await orderApi.payOrder(order.value.id)
    
    if (result.success) {
      paid.value = true
      ElMessage.success('支付成功')
    } else {
      ElMessage.error(result.message || '支付失败，请重试')
    }
  } catch (error) {
    ElMessage.error('支付失败')
  } finally {
    paying.value = false
  }
}

async function handleCancel() {
  try {
    await ElMessageBox.confirm('确定要取消此订单吗？', '取消订单', {
      type: 'warning'
    })
    
    await orderApi.cancelOrder(order.value.id)
    ElMessage.success('订单已取消')
    router.push({ name: 'UserOrders' })
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取消失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.pay-page {
  padding: 60px 0;
}

.pay-card {
  max-width: 600px;
  margin: 0 auto;
  text-align: center;
}

.loading-state {
  padding: 40px;
}

.pay-header {
  margin-bottom: 30px;
  
  .icon {
    font-size: 64px;
    color: #e6a23c;
    
    &.success {
      color: #67c23a;
    }
  }
  
  h2 {
    margin-top: 16px;
    font-size: 24px;
  }
  
  .tips {
    margin-top: 8px;
    color: #909399;
    font-size: 14px;
  }
}

.order-info {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 30px;
  
  .info-row {
    display: flex;
    justify-content: space-between;
    margin-bottom: 12px;
    
    &:last-child {
      margin-bottom: 0;
    }
    
    .label {
      color: #909399;
    }
    
    .value.amount {
      font-size: 24px;
      font-weight: 600;
      color: #f56c6c;
    }
  }
}

.pay-actions {
  h3 {
    font-size: 16px;
    margin-bottom: 16px;
    text-align: left;
  }
  
  .pay-methods {
    display: flex;
    gap: 16px;
    margin-bottom: 24px;
  }
  
  .pay-method {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 16px;
    border: 2px solid #ebeef5;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;
    
    &:hover,
    &.active {
      border-color: #409eff;
      background: #ecf5ff;
    }
    
    .el-icon {
      font-size: 24px;
      color: #409eff;
    }
  }
  
  .el-button--large {
    width: 100%;
    margin-bottom: 12px;
  }
}

.success-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
}

.error-state {
  padding: 60px;
  
  .el-icon {
    font-size: 64px;
    color: #909399;
  }
  
  p {
    margin: 16px 0;
    color: #909399;
  }
}
</style>
