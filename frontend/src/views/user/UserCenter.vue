<template>
  <div class="user-center">
    <div class="container">
      <div class="user-layout">
        <aside class="sidebar card">
          <div class="user-info">
            <el-avatar :size="64" :src="userStore.user?.avatar">
              {{ userStore.user?.nickname?.[0] || userStore.user?.username?.[0] }}
            </el-avatar>
            <h3>{{ userStore.user?.nickname || userStore.user?.username }}</h3>
          </div>
          
          <el-menu :default-active="activeMenu" router>
            <el-menu-item index="/user">
              <el-icon><User /></el-icon>
              <span>个人资料</span>
            </el-menu-item>
            <el-menu-item index="/user/orders">
              <el-icon><Document /></el-icon>
              <span>我的订单</span>
            </el-menu-item>
            <el-menu-item index="/user/addresses">
              <el-icon><Location /></el-icon>
              <span>收货地址</span>
            </el-menu-item>
          </el-menu>
        </aside>
        
        <main class="main">
          <router-view />
        </main>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const userStore = useUserStore()

const activeMenu = computed(() => {
  if (route.path.startsWith('/user/orders')) return '/user/orders'
  if (route.path.startsWith('/user/addresses')) return '/user/addresses'
  return '/user'
})
</script>

<style lang="scss" scoped>
.user-center {
  padding-bottom: 40px;
}

.user-layout {
  display: flex;
  gap: 20px;
}

.sidebar {
  width: 240px;
  flex-shrink: 0;
  
  .user-info {
    text-align: center;
    padding: 20px;
    border-bottom: 1px solid #ebeef5;
    
    h3 {
      margin-top: 12px;
      font-size: 16px;
    }
  }
  
  .el-menu {
    border-right: none;
  }
}

.main {
  flex: 1;
  min-width: 0;
}
</style>
