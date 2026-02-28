<template>
  <div class="dashboard-page">
    <h1 class="page-title">仪表盘</h1>
    
    <div v-loading="loading" class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon" style="background: #409eff;">
          <el-icon><ShoppingCart /></el-icon>
        </div>
        <div class="stat-info">
          <h3>今日订单</h3>
          <p class="stat-value">{{ stats.today_orders }}</p>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon" style="background: #67c23a;">
          <el-icon><Money /></el-icon>
        </div>
        <div class="stat-info">
          <h3>今日收入</h3>
          <p class="stat-value">¥{{ stats.today_revenue?.toFixed(2) || '0.00' }}</p>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon" style="background: #e6a23c;">
          <el-icon><Timer /></el-icon>
        </div>
        <div class="stat-info">
          <h3>待支付订单</h3>
          <p class="stat-value">{{ stats.pending_payment }}</p>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon" style="background: #f56c6c;">
          <el-icon><Van /></el-icon>
        </div>
        <div class="stat-info">
          <h3>待发货订单</h3>
          <p class="stat-value">{{ stats.pending_ship }}</p>
        </div>
      </div>
    </div>
    
    <div class="info-row">
      <div class="info-card">
        <h3>收入统计</h3>
        <div class="revenue-stats">
          <div class="revenue-item">
            <span class="label">本周收入</span>
            <span class="value">¥{{ stats.week_revenue?.toFixed(2) || '0.00' }}</span>
          </div>
          <div class="revenue-item">
            <span class="label">本月收入</span>
            <span class="value">¥{{ stats.month_revenue?.toFixed(2) || '0.00' }}</span>
          </div>
        </div>
      </div>
      
      <div class="info-card">
        <h3>数据概览</h3>
        <div class="overview-stats">
          <div class="overview-item">
            <el-icon><User /></el-icon>
            <span class="label">用户总数</span>
            <span class="value">{{ stats.total_users }}</span>
          </div>
          <div class="overview-item">
            <el-icon><Goods /></el-icon>
            <span class="label">商品总数</span>
            <span class="value">{{ stats.total_products }}</span>
          </div>
          <div class="overview-item">
            <el-icon><Warning /></el-icon>
            <span class="label">库存预警</span>
            <span class="value warning">{{ stats.low_stock }}</span>
          </div>
        </div>
      </div>
    </div>
    
    <div class="quick-actions">
      <h3>快捷操作</h3>
      <div class="action-buttons">
        <el-button type="primary" @click="$router.push('/admin/products/edit')">
          <el-icon><Plus /></el-icon>
          添加商品
        </el-button>
        <el-button @click="$router.push('/admin/orders?status=paid')">
          <el-icon><Van /></el-icon>
          处理发货
        </el-button>
        <el-button @click="$router.push('/admin/products?low_stock=true')">
          <el-icon><Warning /></el-icon>
          库存预警
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const stats = ref({
  today_orders: 0,
  today_revenue: 0,
  week_revenue: 0,
  month_revenue: 0,
  pending_payment: 0,
  pending_ship: 0,
  low_stock: 0,
  total_users: 0,
  total_products: 0
})

onMounted(async () => {
  loading.value = true
  try {
    stats.value = await adminApi.getDashboard()
  } catch (error) {
    console.error('Failed to fetch dashboard:', error)
  } finally {
    loading.value = false
  }
})
</script>

<style lang="scss" scoped>
.dashboard-page {
  .page-title {
    margin-bottom: 24px;
  }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
  
  @media (max-width: 1200px) {
    grid-template-columns: repeat(2, 1fr);
  }
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.stat-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  
  .stat-icon {
    width: 56px;
    height: 56px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    
    .el-icon {
      font-size: 28px;
      color: #fff;
    }
  }
  
  .stat-info {
    h3 {
      font-size: 14px;
      color: #909399;
      margin-bottom: 8px;
    }
    
    .stat-value {
      font-size: 24px;
      font-weight: 600;
      color: #303133;
    }
  }
}

.info-row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 24px;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
  }
}

.info-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  
  h3 {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 20px;
    padding-bottom: 12px;
    border-bottom: 1px solid #ebeef5;
  }
}

.revenue-stats {
  display: flex;
  gap: 40px;
  
  .revenue-item {
    .label {
      display: block;
      color: #909399;
      font-size: 14px;
      margin-bottom: 8px;
    }
    
    .value {
      font-size: 28px;
      font-weight: 600;
      color: #67c23a;
    }
  }
}

.overview-stats {
  display: flex;
  gap: 24px;
  
  .overview-item {
    display: flex;
    align-items: center;
    gap: 8px;
    
    .el-icon {
      font-size: 20px;
      color: #909399;
    }
    
    .label {
      color: #606266;
    }
    
    .value {
      font-weight: 600;
      color: #303133;
      
      &.warning {
        color: #f56c6c;
      }
    }
  }
}

.quick-actions {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  
  h3 {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 16px;
  }
  
  .action-buttons {
    display: flex;
    gap: 12px;
  }
}
</style>
