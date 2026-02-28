<template>
  <div class="main-layout">
    <header class="header">
      <div class="container header-content">
        <router-link to="/" class="logo">
          <el-icon><Shop /></el-icon>
          <span>购物商城</span>
        </router-link>
        
        <div class="search-box">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索商品..."
            @keyup.enter="handleSearch"
            clearable
          >
            <template #append>
              <el-button @click="handleSearch">
                <el-icon><Search /></el-icon>
              </el-button>
            </template>
          </el-input>
        </div>
        
        <nav class="nav-right">
          <router-link to="/cart" class="cart-link">
            <el-badge :value="cartStore.totalCount" :hidden="cartStore.totalCount === 0">
              <el-icon :size="22"><ShoppingCart /></el-icon>
            </el-badge>
            <span>购物车</span>
          </router-link>
          
          <template v-if="userStore.isLoggedIn">
            <el-dropdown @command="handleUserCommand">
              <span class="user-dropdown">
                <el-avatar :size="28" :src="userStore.user?.avatar">
                  {{ userStore.user?.nickname?.[0] || userStore.user?.username?.[0] }}
                </el-avatar>
                <span>{{ userStore.user?.nickname || userStore.user?.username }}</span>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">
                    <el-icon><User /></el-icon>
                    个人中心
                  </el-dropdown-item>
                  <el-dropdown-item command="orders">
                    <el-icon><Document /></el-icon>
                    我的订单
                  </el-dropdown-item>
                  <el-dropdown-item v-if="userStore.isAdmin" command="admin" divided>
                    <el-icon><Setting /></el-icon>
                    后台管理
                  </el-dropdown-item>
                  <el-dropdown-item command="logout" divided>
                    <el-icon><SwitchButton /></el-icon>
                    退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <router-link to="/login" class="auth-link">登录</router-link>
            <router-link to="/register" class="auth-link">注册</router-link>
          </template>
        </nav>
      </div>
    </header>
    
    <main class="main-content">
      <router-view />
    </main>
    
    <footer class="footer">
      <div class="container">
        <p>&copy; 2024 购物商城. All rights reserved.</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'

const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const searchKeyword = ref('')

function handleSearch() {
  if (searchKeyword.value.trim()) {
    router.push({ name: 'Products', query: { keyword: searchKeyword.value } })
  }
}

function handleUserCommand(command) {
  switch (command) {
    case 'profile':
      router.push({ name: 'UserProfile' })
      break
    case 'orders':
      router.push({ name: 'UserOrders' })
      break
    case 'admin':
      router.push({ name: 'AdminDashboard' })
      break
    case 'logout':
      userStore.logout()
      cartStore.clearCart()
      router.push({ name: 'Home' })
      break
  }
}
</script>

<style lang="scss" scoped>
.main-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  z-index: 100;
  
  .header-content {
    display: flex;
    align-items: center;
    height: 64px;
    gap: 30px;
  }
  
  .logo {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 20px;
    font-weight: 600;
    color: #409eff;
    white-space: nowrap;
    
    .el-icon {
      font-size: 28px;
    }
  }
  
  .search-box {
    flex: 1;
    max-width: 500px;
    
    :deep(.el-input-group__append) {
      background-color: #409eff;
      color: #fff;
      border-color: #409eff;
    }
  }
  
  .nav-right {
    display: flex;
    align-items: center;
    gap: 24px;
  }
  
  .cart-link {
    display: flex;
    align-items: center;
    gap: 4px;
    color: #606266;
    transition: color 0.3s;
    
    &:hover {
      color: #409eff;
    }
  }
  
  .user-dropdown {
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    
    &:hover {
      color: #409eff;
    }
  }
  
  .auth-link {
    color: #606266;
    transition: color 0.3s;
    
    &:hover {
      color: #409eff;
    }
  }
}

.main-content {
  flex: 1;
  padding: 20px 0;
}

.footer {
  background: #fff;
  padding: 20px 0;
  text-align: center;
  color: #909399;
  font-size: 13px;
  margin-top: auto;
}
</style>
