<template>
  <div class="cart-page">
    <div class="container">
      <h1 class="page-title">购物车</h1>
      
      <div v-if="cartStore.items.length === 0" class="empty-state card">
        <el-icon><ShoppingCart /></el-icon>
        <p>购物车是空的</p>
        <el-button type="primary" @click="$router.push('/products')">去逛逛</el-button>
      </div>
      
      <template v-else>
        <div class="cart-list card">
          <div class="cart-header">
            <el-checkbox
              v-model="selectAll"
              @change="handleSelectAll"
            >
              全选
            </el-checkbox>
            <span class="col-product">商品信息</span>
            <span class="col-price">单价</span>
            <span class="col-quantity">数量</span>
            <span class="col-subtotal">小计</span>
            <span class="col-action">操作</span>
          </div>
          
          <div
            v-for="item in cartStore.items"
            :key="item.id"
            class="cart-item"
          >
            <el-checkbox
              v-model="selectedIds"
              :value="item.id"
              :disabled="!item.is_on_sale"
            />
            <div class="col-product">
              <img
                :src="item.product_image || 'https://picsum.photos/seed/default/100/100'"
                class="product-image"
                @click="goToProduct(item.product_id)"
              />
              <div class="product-info">
                <h4 @click="goToProduct(item.product_id)">{{ item.product_name }}</h4>
                <p v-if="item.spec_value" class="spec">{{ item.spec_name }}: {{ item.spec_value }}</p>
                <el-tag v-if="!item.is_on_sale" type="info" size="small">已下架</el-tag>
              </div>
            </div>
            <div class="col-price">
              <span class="price">{{ (item.product_price + item.price_adjustment).toFixed(2) }}</span>
            </div>
            <div class="col-quantity">
              <el-input-number
                v-model="item.quantity"
                :min="1"
                :max="item.stock"
                :disabled="!item.is_on_sale"
                size="small"
                @change="(val) => handleQuantityChange(item.id, val)"
              />
            </div>
            <div class="col-subtotal">
              <span class="price">{{ item.subtotal.toFixed(2) }}</span>
            </div>
            <div class="col-action">
              <el-button type="danger" text @click="handleRemove(item.id)">
                删除
              </el-button>
            </div>
          </div>
        </div>
        
        <div class="cart-footer card">
          <div class="footer-left">
            <el-checkbox v-model="selectAll" @change="handleSelectAll">全选</el-checkbox>
            <el-button text @click="handleRemoveSelected">删除选中</el-button>
          </div>
          <div class="footer-right">
            <span class="selected-count">已选 {{ selectedIds.length }} 件</span>
            <span class="total-amount">
              合计：<span class="price">{{ selectedTotal.toFixed(2) }}</span>
            </span>
            <el-button
              type="danger"
              size="large"
              :disabled="selectedIds.length === 0"
              @click="handleCheckout"
            >
              结算
            </el-button>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useCartStore } from '@/stores/cart'

const router = useRouter()
const cartStore = useCartStore()

const selectedIds = ref([])

const selectAll = computed({
  get() {
    const validItems = cartStore.items.filter(item => item.is_on_sale)
    return validItems.length > 0 && selectedIds.value.length === validItems.length
  },
  set(val) {
    // Handled by handleSelectAll
  }
})

const selectedTotal = computed(() => {
  return cartStore.items
    .filter(item => selectedIds.value.includes(item.id))
    .reduce((sum, item) => sum + item.subtotal, 0)
})

// Auto-select all valid items on load
watch(() => cartStore.items, (items) => {
  selectedIds.value = items.filter(item => item.is_on_sale).map(item => item.id)
}, { immediate: true })

function handleSelectAll(val) {
  if (val) {
    selectedIds.value = cartStore.items.filter(item => item.is_on_sale).map(item => item.id)
  } else {
    selectedIds.value = []
  }
}

async function handleQuantityChange(itemId, quantity) {
  try {
    await cartStore.updateItemQuantity(itemId, quantity)
  } catch (error) {
    ElMessage.error('更新失败')
  }
}

async function handleRemove(itemId) {
  try {
    await ElMessageBox.confirm('确定要删除该商品吗？', '提示', {
      type: 'warning'
    })
    await cartStore.removeItem(itemId)
    selectedIds.value = selectedIds.value.filter(id => id !== itemId)
    ElMessage.success('已删除')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

async function handleRemoveSelected() {
  if (selectedIds.value.length === 0) return
  
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedIds.value.length} 件商品吗？`, '提示', {
      type: 'warning'
    })
    
    for (const id of selectedIds.value) {
      await cartStore.removeItem(id)
    }
    selectedIds.value = []
    ElMessage.success('已删除')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

function handleCheckout() {
  const selectedItems = cartStore.items
    .filter(item => selectedIds.value.includes(item.id))
    .map(item => ({
      product_id: item.product_id,
      spec_id: item.spec_id,
      quantity: item.quantity
    }))
  
  sessionStorage.setItem('checkoutItems', JSON.stringify(selectedItems))
  sessionStorage.setItem('fromCart', 'true')
  router.push({ name: 'Checkout' })
}

function goToProduct(id) {
  router.push({ name: 'ProductDetail', params: { id } })
}
</script>

<style lang="scss" scoped>
.cart-page {
  padding-bottom: 40px;
}

.cart-list {
  margin-bottom: 20px;
}

.cart-header {
  display: flex;
  align-items: center;
  padding: 16px 20px;
  background: #f5f7fa;
  border-radius: 8px 8px 0 0;
  font-weight: 500;
  color: #606266;
  
  .col-product {
    flex: 1;
    margin-left: 20px;
  }
  
  .col-price,
  .col-quantity,
  .col-subtotal,
  .col-action {
    width: 120px;
    text-align: center;
  }
}

.cart-item {
  display: flex;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #ebeef5;
  
  &:last-child {
    border-bottom: none;
  }
  
  .col-product {
    flex: 1;
    display: flex;
    align-items: center;
    margin-left: 20px;
    
    .product-image {
      width: 80px;
      height: 80px;
      object-fit: cover;
      border-radius: 4px;
      cursor: pointer;
    }
    
    .product-info {
      margin-left: 16px;
      
      h4 {
        font-size: 14px;
        margin-bottom: 8px;
        cursor: pointer;
        
        &:hover {
          color: #409eff;
        }
      }
      
      .spec {
        font-size: 12px;
        color: #909399;
      }
    }
  }
  
  .col-price,
  .col-quantity,
  .col-subtotal,
  .col-action {
    width: 120px;
    text-align: center;
  }
  
  .col-subtotal .price {
    font-weight: 600;
  }
}

.cart-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  position: sticky;
  bottom: 0;
  
  .footer-left {
    display: flex;
    align-items: center;
    gap: 16px;
  }
  
  .footer-right {
    display: flex;
    align-items: center;
    gap: 24px;
    
    .selected-count {
      color: #606266;
    }
    
    .total-amount {
      font-size: 14px;
      
      .price {
        font-size: 24px;
        font-weight: 600;
        color: #f56c6c;
        
        &::before {
          content: '¥';
          font-size: 14px;
        }
      }
    }
  }
}
</style>
