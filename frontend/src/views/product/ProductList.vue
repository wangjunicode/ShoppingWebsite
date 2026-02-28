<template>
  <div class="product-list-page">
    <div class="container">
      <div class="page-layout">
        <!-- Sidebar -->
        <aside class="sidebar">
          <div class="card">
            <h3 class="sidebar-title">商品分类</h3>
            <el-tree
              :data="categories"
              :props="{ label: 'name', children: 'children' }"
              :default-expanded-keys="expandedKeys"
              node-key="id"
              highlight-current
              @node-click="handleCategoryClick"
            />
          </div>
        </aside>
        
        <!-- Main content -->
        <main class="main">
          <!-- Toolbar -->
          <div class="toolbar card">
            <div class="sort-options">
              <span class="label">排序：</span>
              <el-radio-group v-model="sortBy" @change="handleSearch">
                <el-radio-button value="sales">销量</el-radio-button>
                <el-radio-button value="price">价格</el-radio-button>
                <el-radio-button value="created_at">最新</el-radio-button>
              </el-radio-group>
              <el-button
                v-if="sortBy === 'price'"
                :icon="sortOrder === 'asc' ? 'SortUp' : 'SortDown'"
                text
                @click="toggleSortOrder"
              >
                {{ sortOrder === 'asc' ? '价格升序' : '价格降序' }}
              </el-button>
            </div>
            
            <div class="filter-options">
              <el-input
                v-model="priceMin"
                placeholder="最低价"
                style="width: 100px"
                @change="handleSearch"
              />
              <span>-</span>
              <el-input
                v-model="priceMax"
                placeholder="最高价"
                style="width: 100px"
                @change="handleSearch"
              />
            </div>
          </div>
          
          <!-- Product grid -->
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
          
          <!-- Empty state -->
          <div v-if="!loading && products.length === 0" class="empty-state card">
            <el-icon><Box /></el-icon>
            <p>暂无商品</p>
          </div>
          
          <!-- Pagination -->
          <div v-if="totalPages > 1" class="pagination">
            <el-pagination
              v-model:current-page="currentPage"
              :page-size="pageSize"
              :total="total"
              layout="prev, pager, next"
              @current-change="handlePageChange"
            />
          </div>
        </main>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { productApi } from '@/api/product'

const route = useRoute()
const router = useRouter()

const loading = ref(false)
const categories = ref([])
const products = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)

const categoryId = ref(null)
const keyword = ref('')
const sortBy = ref('sales')
const sortOrder = ref('desc')
const priceMin = ref('')
const priceMax = ref('')

const totalPages = computed(() => Math.ceil(total.value / pageSize.value))
const expandedKeys = computed(() => categoryId.value ? [categoryId.value] : [])

watch(() => route.query, (query) => {
  categoryId.value = query.category_id ? Number(query.category_id) : null
  keyword.value = query.keyword || ''
  currentPage.value = 1
  fetchProducts()
}, { immediate: true })

onMounted(async () => {
  await fetchCategories()
})

async function fetchCategories() {
  try {
    const data = await productApi.getCategories()
    categories.value = data
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  }
}

async function fetchProducts() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      sort_by: sortBy.value,
      sort_order: sortOrder.value
    }
    
    if (categoryId.value) params.category_id = categoryId.value
    if (keyword.value) params.keyword = keyword.value
    if (priceMin.value) params.min_price = Number(priceMin.value)
    if (priceMax.value) params.max_price = Number(priceMax.value)
    
    const data = await productApi.getProducts(params)
    products.value = data.items
    total.value = data.total
  } catch (error) {
    console.error('Failed to fetch products:', error)
  } finally {
    loading.value = false
  }
}

function handleCategoryClick(category) {
  router.push({ name: 'Products', query: { category_id: category.id } })
}

function handleSearch() {
  currentPage.value = 1
  fetchProducts()
}

function handlePageChange(page) {
  currentPage.value = page
  fetchProducts()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

function toggleSortOrder() {
  sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  handleSearch()
}

function goToProduct(id) {
  router.push({ name: 'ProductDetail', params: { id } })
}
</script>

<style lang="scss" scoped>
.product-list-page {
  padding-bottom: 40px;
}

.page-layout {
  display: flex;
  gap: 20px;
}

.sidebar {
  width: 220px;
  flex-shrink: 0;
  
  .sidebar-title {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid #ebeef5;
  }
  
  :deep(.el-tree-node__content) {
    height: 36px;
  }
}

.main {
  flex: 1;
  min-width: 0;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 12px;
  
  .sort-options {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .label {
      color: #606266;
    }
  }
  
  .filter-options {
    display: flex;
    align-items: center;
    gap: 8px;
  }
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  
  @media (max-width: 1200px) {
    grid-template-columns: repeat(3, 1fr);
  }
  
  @media (max-width: 900px) {
    grid-template-columns: repeat(2, 1fr);
  }
}

.pagination {
  margin-top: 24px;
  display: flex;
  justify-content: center;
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
