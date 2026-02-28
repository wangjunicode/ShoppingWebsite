<template>
  <div class="home-page">
    <div class="container">
      <!-- Banner -->
      <div class="banner">
        <el-carousel height="400px">
          <el-carousel-item v-for="i in 3" :key="i">
            <div class="banner-item" :style="{ background: bannerColors[i - 1] }">
              <h2>欢迎来到购物商城</h2>
              <p>发现优质好物，享受品质生活</p>
            </div>
          </el-carousel-item>
        </el-carousel>
      </div>
      
      <!-- Categories -->
      <section class="section categories-section">
        <h2 class="section-title">商品分类</h2>
        <div class="categories-grid">
          <div
            v-for="category in categories"
            :key="category.id"
            class="category-card"
            @click="goToCategory(category.id)"
          >
            <el-icon :size="32">
              <component :is="category.icon || 'Goods'" />
            </el-icon>
            <span>{{ category.name }}</span>
          </div>
        </div>
      </section>
      
      <!-- Hot Products -->
      <section class="section">
        <div class="section-header">
          <h2 class="section-title">热门商品</h2>
          <router-link to="/products" class="view-all">
            查看全部
            <el-icon><ArrowRight /></el-icon>
          </router-link>
        </div>
        
        <div v-loading="loading" class="products-grid">
          <div
            v-for="product in products"
            :key="product.id"
            class="product-card"
            @click="goToProduct(product.id)"
          >
            <img
              :src="product.image || 'https://picsum.photos/seed/default/400/400'"
              :alt="product.name"
              class="product-image"
            />
            <div class="product-info">
              <h3 class="product-name">{{ product.name }}</h3>
              <div class="product-price">
                <span class="current-price">{{ product.price.toFixed(2) }}</span>
                <span v-if="product.original_price" class="original-price">
                  {{ product.original_price.toFixed(2) }}
                </span>
              </div>
              <div class="product-sales">已售 {{ product.sales }}</div>
            </div>
          </div>
        </div>
        
        <div v-if="!loading && products.length === 0" class="empty-state">
          <el-icon><Box /></el-icon>
          <p>暂无商品</p>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { productApi } from '@/api/product'

const router = useRouter()

const loading = ref(false)
const categories = ref([])
const products = ref([])

const bannerColors = [
  'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
  'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)'
]

onMounted(async () => {
  await Promise.all([
    fetchCategories(),
    fetchProducts()
  ])
})

async function fetchCategories() {
  try {
    const data = await productApi.getCategories()
    categories.value = data.slice(0, 8) // Show top 8 categories
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  }
}

async function fetchProducts() {
  loading.value = true
  try {
    const data = await productApi.getProducts({
      page: 1,
      page_size: 8,
      sort_by: 'sales',
      sort_order: 'desc'
    })
    products.value = data.items
  } catch (error) {
    console.error('Failed to fetch products:', error)
  } finally {
    loading.value = false
  }
}

function goToCategory(id) {
  router.push({ name: 'Products', query: { category_id: id } })
}

function goToProduct(id) {
  router.push({ name: 'ProductDetail', params: { id } })
}
</script>

<style lang="scss" scoped>
.home-page {
  padding-bottom: 40px;
}

.banner {
  margin-bottom: 30px;
  border-radius: 12px;
  overflow: hidden;
  
  .banner-item {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #fff;
    
    h2 {
      font-size: 36px;
      margin-bottom: 16px;
    }
    
    p {
      font-size: 18px;
      opacity: 0.9;
    }
  }
}

.section {
  margin-bottom: 40px;
  
  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
  }
  
  .section-title {
    font-size: 22px;
    font-weight: 600;
    color: #303133;
    margin-bottom: 20px;
    
    .section-header & {
      margin-bottom: 0;
    }
  }
  
  .view-all {
    display: flex;
    align-items: center;
    gap: 4px;
    color: #409eff;
    font-size: 14px;
    
    &:hover {
      opacity: 0.8;
    }
  }
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 16px;
  
  @media (max-width: 992px) {
    grid-template-columns: repeat(4, 1fr);
  }
  
  @media (max-width: 576px) {
    grid-template-columns: repeat(2, 1fr);
  }
}

.category-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px 16px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  
  &:hover {
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    transform: translateY(-2px);
  }
  
  .el-icon {
    color: #409eff;
    margin-bottom: 8px;
  }
  
  span {
    display: block;
    font-size: 14px;
    color: #303133;
  }
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  
  @media (max-width: 992px) {
    grid-template-columns: repeat(3, 1fr);
  }
  
  @media (max-width: 768px) {
    grid-template-columns: repeat(2, 1fr);
  }
  
  @media (max-width: 480px) {
    grid-template-columns: 1fr;
  }
}

.original-price {
  color: #909399;
  text-decoration: line-through;
  font-size: 12px;
  margin-left: 8px;
  
  &::before {
    content: '¥';
  }
}
</style>
