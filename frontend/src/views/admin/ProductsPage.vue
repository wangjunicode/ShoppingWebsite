<template>
  <div class="products-page">
    <div class="page-header">
      <h1 class="page-title">商品管理</h1>
      <el-button type="primary" @click="$router.push('/admin/products/edit')">
        <el-icon><Plus /></el-icon>
        添加商品
      </el-button>
    </div>
    
    <div class="filter-bar">
      <el-input
        v-model="keyword"
        placeholder="搜索商品名称"
        clearable
        style="width: 200px"
        @change="handleSearch"
      />
      <el-select v-model="categoryId" placeholder="选择分类" clearable @change="handleSearch">
        <el-option
          v-for="cat in flatCategories"
          :key="cat.id"
          :label="cat.name"
          :value="cat.id"
        />
      </el-select>
      <el-select v-model="isOnSale" placeholder="上架状态" clearable @change="handleSearch">
        <el-option label="已上架" :value="true" />
        <el-option label="已下架" :value="false" />
      </el-select>
    </div>
    
    <el-table :data="products" v-loading="loading" stripe>
      <el-table-column label="商品" min-width="300">
        <template #default="{ row }">
          <div class="product-cell">
            <img :src="row.image || 'https://picsum.photos/seed/default/60/60'" class="product-image" />
            <div class="product-info">
              <h4>{{ row.name }}</h4>
              <p class="id">ID: {{ row.id }}</p>
            </div>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="价格" width="120">
        <template #default="{ row }">
          <span class="price">¥{{ row.price.toFixed(2) }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="stock" label="库存" width="100">
        <template #default="{ row }">
          <span :class="{ 'low-stock': row.stock < 10 }">{{ row.stock }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="sales" label="销量" width="100" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_on_sale ? 'success' : 'info'">
            {{ row.is_on_sale ? '上架' : '下架' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button text @click="handleEdit(row.id)">编辑</el-button>
          <el-button
            text
            :type="row.is_on_sale ? 'warning' : 'success'"
            @click="handleToggleStatus(row)"
          >
            {{ row.is_on_sale ? '下架' : '上架' }}
          </el-button>
          <el-button text type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <div v-if="totalPages > 1" class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        @current-change="fetchProducts"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'

const router = useRouter()

const loading = ref(false)
const products = ref([])
const categories = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const categoryId = ref(null)
const isOnSale = ref(null)

const totalPages = computed(() => Math.ceil(total.value / pageSize.value))

const flatCategories = computed(() => {
  const result = []
  for (const cat of categories.value) {
    result.push({ id: cat.id, name: cat.name })
    for (const child of cat.children || []) {
      result.push({ id: child.id, name: `  ${child.name}` })
    }
  }
  return result
})

onMounted(async () => {
  await Promise.all([
    fetchCategories(),
    fetchProducts()
  ])
})

async function fetchCategories() {
  try {
    categories.value = await adminApi.getCategories()
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  }
}

async function fetchProducts() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    }
    if (keyword.value) params.keyword = keyword.value
    if (categoryId.value) params.category_id = categoryId.value
    if (isOnSale.value !== null) params.is_on_sale = isOnSale.value
    
    const data = await adminApi.getProducts(params)
    products.value = data.items
    total.value = data.total
  } catch (error) {
    console.error('Failed to fetch products:', error)
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  fetchProducts()
}

function handleEdit(id) {
  router.push(`/admin/products/edit/${id}`)
}

async function handleToggleStatus(product) {
  try {
    await adminApi.updateProductStatus(product.id, !product.is_on_sale)
    ElMessage.success(product.is_on_sale ? '已下架' : '已上架')
    await fetchProducts()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

async function handleDelete(id) {
  try {
    await ElMessageBox.confirm('确定要删除此商品吗？', '删除商品', {
      type: 'warning'
    })
    
    await adminApi.deleteProduct(id)
    ElMessage.success('删除成功')
    await fetchProducts()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.products-page {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  
  .page-title {
    margin: 0;
  }
}

.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.product-cell {
  display: flex;
  align-items: center;
  gap: 12px;
  
  .product-image {
    width: 60px;
    height: 60px;
    object-fit: cover;
    border-radius: 4px;
  }
  
  .product-info {
    h4 {
      font-size: 14px;
      margin-bottom: 4px;
    }
    
    .id {
      font-size: 12px;
      color: #909399;
    }
  }
}

.price {
  color: #f56c6c;
  font-weight: 600;
}

.low-stock {
  color: #f56c6c;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
