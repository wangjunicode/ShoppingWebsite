<template>
  <div class="product-detail-page">
    <div class="container">
      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="10" animated />
      </div>
      
      <template v-else-if="product">
        <div class="product-main card">
          <div class="product-gallery">
            <div class="main-image">
              <img :src="currentImage" :alt="product.name" />
            </div>
            <div v-if="product.images.length > 1" class="thumbnails">
              <img
                v-for="(img, index) in product.images"
                :key="index"
                :src="img.url"
                :class="{ active: currentImageIndex === index }"
                @click="currentImageIndex = index"
              />
            </div>
          </div>
          
          <div class="product-info">
            <h1 class="product-name">{{ product.name }}</h1>
            <p class="product-desc">{{ product.description }}</p>
            
            <div class="price-section">
              <span class="label">价格</span>
              <span class="current-price">¥{{ finalPrice.toFixed(2) }}</span>
              <span v-if="product.original_price" class="original-price">
                ¥{{ product.original_price.toFixed(2) }}
              </span>
            </div>
            
            <div class="sales-info">
              <span>销量：{{ product.sales }}</span>
              <span>库存：{{ availableStock }}</span>
            </div>
            
            <!-- Specifications -->
            <div v-if="groupedSpecs.length > 0" class="specs-section">
              <div v-for="group in groupedSpecs" :key="group.name" class="spec-group">
                <span class="label">{{ group.name }}</span>
                <div class="spec-options">
                  <span
                    v-for="spec in group.specs"
                    :key="spec.id"
                    :class="['spec-option', { active: selectedSpec?.id === spec.id, disabled: spec.stock === 0 }]"
                    @click="selectSpec(spec)"
                  >
                    {{ spec.value }}
                    <span v-if="spec.price_adjustment > 0">(+¥{{ spec.price_adjustment }})</span>
                  </span>
                </div>
              </div>
            </div>
            
            <!-- Quantity -->
            <div class="quantity-section">
              <span class="label">数量</span>
              <el-input-number
                v-model="quantity"
                :min="1"
                :max="availableStock"
                :disabled="availableStock === 0"
              />
            </div>
            
            <!-- Actions -->
            <div class="actions">
              <el-button
                type="warning"
                size="large"
                :disabled="availableStock === 0"
                @click="handleAddToCart"
              >
                <el-icon><ShoppingCart /></el-icon>
                加入购物车
              </el-button>
              <el-button
                type="danger"
                size="large"
                :disabled="availableStock === 0"
                @click="handleBuyNow"
              >
                立即购买
              </el-button>
            </div>
          </div>
        </div>
        
        <!-- Product detail -->
        <div class="product-detail card">
          <h2>商品详情</h2>
          <div class="detail-content" v-html="product.detail_html || '<p>暂无详情</p>'"></div>
        </div>
      </template>
      
      <div v-else class="empty-state card">
        <el-icon><WarningFilled /></el-icon>
        <p>商品不存在</p>
        <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { productApi } from '@/api/product'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

const loading = ref(true)
const product = ref(null)
const currentImageIndex = ref(0)
const selectedSpec = ref(null)
const quantity = ref(1)

const currentImage = computed(() => {
  if (product.value?.images?.length > 0) {
    return product.value.images[currentImageIndex.value]?.url
  }
  return 'https://picsum.photos/seed/default/400/400'
})

const groupedSpecs = computed(() => {
  if (!product.value?.specs?.length) return []
  
  const groups = {}
  for (const spec of product.value.specs) {
    if (!groups[spec.name]) {
      groups[spec.name] = { name: spec.name, specs: [] }
    }
    groups[spec.name].specs.push(spec)
  }
  return Object.values(groups)
})

const finalPrice = computed(() => {
  let price = product.value?.price || 0
  if (selectedSpec.value) {
    price += selectedSpec.value.price_adjustment
  }
  return price
})

const availableStock = computed(() => {
  if (selectedSpec.value) {
    return selectedSpec.value.stock
  }
  return product.value?.stock || 0
})

onMounted(async () => {
  await fetchProduct()
})

async function fetchProduct() {
  loading.value = true
  try {
    const id = route.params.id
    product.value = await productApi.getProduct(id)
    
    // Auto-select first available spec
    if (product.value.specs?.length > 0) {
      const availableSpec = product.value.specs.find(s => s.stock > 0)
      if (availableSpec) {
        selectedSpec.value = availableSpec
      }
    }
  } catch (error) {
    console.error('Failed to fetch product:', error)
    product.value = null
  } finally {
    loading.value = false
  }
}

function selectSpec(spec) {
  if (spec.stock === 0) return
  selectedSpec.value = spec
  quantity.value = 1
}

async function handleAddToCart() {
  if (groupedSpecs.value.length > 0 && !selectedSpec.value) {
    ElMessage.warning('请选择商品规格')
    return
  }
  
  try {
    await cartStore.addItem(product.value.id, selectedSpec.value?.id, quantity.value)
    ElMessage.success('已添加到购物车')
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

async function handleBuyNow() {
  if (!userStore.isLoggedIn) {
    router.push({ name: 'Login', query: { redirect: route.fullPath } })
    return
  }
  
  if (groupedSpecs.value.length > 0 && !selectedSpec.value) {
    ElMessage.warning('请选择商品规格')
    return
  }
  
  // Store checkout data
  sessionStorage.setItem('checkoutItems', JSON.stringify([{
    product_id: product.value.id,
    spec_id: selectedSpec.value?.id,
    quantity: quantity.value
  }]))
  
  router.push({ name: 'Checkout' })
}
</script>

<style lang="scss" scoped>
.product-detail-page {
  padding-bottom: 40px;
}

.loading-state {
  padding: 40px;
  background: #fff;
  border-radius: 8px;
}

.product-main {
  display: flex;
  gap: 40px;
  margin-bottom: 20px;
  
  @media (max-width: 768px) {
    flex-direction: column;
  }
}

.product-gallery {
  width: 400px;
  flex-shrink: 0;
  
  @media (max-width: 768px) {
    width: 100%;
  }
  
  .main-image {
    width: 100%;
    aspect-ratio: 1;
    border-radius: 8px;
    overflow: hidden;
    background: #f5f7fa;
    
    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }
  
  .thumbnails {
    display: flex;
    gap: 8px;
    margin-top: 12px;
    
    img {
      width: 60px;
      height: 60px;
      object-fit: cover;
      border-radius: 4px;
      cursor: pointer;
      border: 2px solid transparent;
      transition: border-color 0.3s;
      
      &.active {
        border-color: #409eff;
      }
    }
  }
}

.product-info {
  flex: 1;
  
  .product-name {
    font-size: 24px;
    font-weight: 600;
    margin-bottom: 12px;
    line-height: 1.4;
  }
  
  .product-desc {
    color: #606266;
    margin-bottom: 20px;
  }
  
  .price-section {
    background: #fdf6ec;
    padding: 16px;
    border-radius: 8px;
    margin-bottom: 16px;
    
    .label {
      color: #909399;
      margin-right: 12px;
    }
    
    .current-price {
      font-size: 28px;
      font-weight: 600;
      color: #f56c6c;
    }
    
    .original-price {
      color: #909399;
      text-decoration: line-through;
      margin-left: 12px;
    }
  }
  
  .sales-info {
    color: #909399;
    font-size: 13px;
    margin-bottom: 20px;
    
    span {
      margin-right: 20px;
    }
  }
  
  .specs-section {
    margin-bottom: 20px;
    
    .spec-group {
      margin-bottom: 16px;
      
      .label {
        display: block;
        color: #909399;
        margin-bottom: 8px;
      }
      
      .spec-options {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
      }
      
      .spec-option {
        padding: 8px 16px;
        border: 1px solid #dcdfe6;
        border-radius: 4px;
        cursor: pointer;
        transition: all 0.3s;
        
        &:hover:not(.disabled) {
          border-color: #409eff;
        }
        
        &.active {
          border-color: #409eff;
          background: #ecf5ff;
          color: #409eff;
        }
        
        &.disabled {
          background: #f5f7fa;
          color: #c0c4cc;
          cursor: not-allowed;
        }
      }
    }
  }
  
  .quantity-section {
    display: flex;
    align-items: center;
    margin-bottom: 24px;
    
    .label {
      color: #909399;
      margin-right: 12px;
    }
  }
  
  .actions {
    display: flex;
    gap: 16px;
    
    .el-button {
      padding: 12px 32px;
      font-size: 16px;
    }
  }
}

.product-detail {
  h2 {
    font-size: 18px;
    font-weight: 600;
    padding-bottom: 16px;
    border-bottom: 1px solid #ebeef5;
    margin-bottom: 20px;
  }
  
  .detail-content {
    color: #606266;
    line-height: 1.8;
    
    :deep(img) {
      max-width: 100%;
    }
  }
}
</style>
