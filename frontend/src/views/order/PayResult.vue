<template>
  <div class="pay-result-page">
    <div class="container">
      <div class="result-card card">
        <el-icon class="icon success"><CircleCheckFilled /></el-icon>
        <h2>支付成功</h2>
        <p>感谢您的购买，我们会尽快为您发货</p>
        
        <div class="actions">
          <el-button type="primary" @click="$router.push({ name: 'UserOrders' })">
            查看订单
          </el-button>
          <el-button @click="$router.push({ name: 'Home' })">
            继续购物
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
</script>

<style lang="scss" scoped>
.pay-result-page {
  padding: 60px 0;
}

.result-card {
  max-width: 500px;
  margin: 0 auto;
  text-align: center;
  padding: 60px;
  
  .icon {
    font-size: 80px;
    
    &.success {
      color: #67c23a;
    }
  }
  
  h2 {
    margin-top: 20px;
    font-size: 24px;
  }
  
  p {
    margin-top: 12px;
    color: #909399;
  }
  
  .actions {
    margin-top: 30px;
    display: flex;
    justify-content: center;
    gap: 16px;
  }
}
</style>
