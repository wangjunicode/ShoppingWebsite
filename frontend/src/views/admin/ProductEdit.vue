<template>
  <div class="product-edit-page">
    <div class="page-header">
      <el-button @click="$router.back()">
        <el-icon><ArrowLeft /></el-icon>
        返回
      </el-button>
      <h1 class="page-title">{{ isEdit ? '编辑商品' : '添加商品' }}</h1>
    </div>
    
    <div v-loading="loading" class="form-card">
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="商品名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入商品名称" />
        </el-form-item>
        
        <el-form-item label="商品分类" prop="category_id">
          <el-select v-model="form.category_id" placeholder="选择分类">
            <el-option
              v-for="cat in flatCategories"
              :key="cat.id"
              :label="cat.name"
              :value="cat.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="商品价格" prop="price">
          <el-input-number v-model="form.price" :min="0" :precision="2" />
        </el-form-item>
        
        <el-form-item label="原价">
          <el-input-number v-model="form.original_price" :min="0" :precision="2" />
        </el-form-item>
        
        <el-form-item label="库存" prop="stock">
          <el-input-number v-model="form.stock" :min="0" />
        </el-form-item>
        
        <el-form-item label="商品简介">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入商品简介"
          />
        </el-form-item>
        
        <el-form-item label="商品图片">
          <div class="images-editor">
            <div v-for="(img, index) in form.images" :key="index" class="image-item">
              <img :src="img.url" />
              <el-button class="remove-btn" type="danger" circle size="small" @click="removeImage(index)">
                <el-icon><Close /></el-icon>
              </el-button>
            </div>
            <div class="image-add">
              <el-input
                v-model="newImageUrl"
                placeholder="输入图片URL"
                style="width: 200px"
              />
              <el-button @click="addImage">添加</el-button>
            </div>
          </div>
        </el-form-item>
        
        <el-form-item label="商品规格">
          <div class="specs-editor">
            <div v-for="(spec, index) in form.specs" :key="index" class="spec-item">
              <el-input v-model="spec.name" placeholder="规格名" style="width: 100px" />
              <el-input v-model="spec.value" placeholder="规格值" style="width: 100px" />
              <el-input-number v-model="spec.price_adjustment" placeholder="价格调整" :precision="2" style="width: 120px" />
              <el-input-number v-model="spec.stock" placeholder="库存" :min="0" style="width: 100px" />
              <el-button type="danger" circle size="small" @click="removeSpec(index)">
                <el-icon><Close /></el-icon>
              </el-button>
            </div>
            <el-button @click="addSpec">添加规格</el-button>
          </div>
        </el-form-item>
        
        <el-form-item label="商品详情">
          <el-input
            v-model="form.detail_html"
            type="textarea"
            :rows="6"
            placeholder="支持HTML格式"
          />
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" :loading="saving" @click="handleSave">
            保存
          </el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/admin'
import { productApi } from '@/api/product'

const route = useRoute()
const router = useRouter()

const isEdit = computed(() => !!route.params.id)
const loading = ref(false)
const saving = ref(false)
const categories = ref([])
const formRef = ref(null)
const newImageUrl = ref('')

const form = ref({
  name: '',
  category_id: null,
  price: 0,
  original_price: null,
  stock: 0,
  description: '',
  detail_html: '',
  images: [],
  specs: []
})

const rules = {
  name: [{ required: true, message: '请输入商品名称', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择分类', trigger: 'change' }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }]
}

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
  await fetchCategories()
  
  if (isEdit.value) {
    await fetchProduct()
  }
})

async function fetchCategories() {
  try {
    categories.value = await adminApi.getCategories()
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  }
}

async function fetchProduct() {
  loading.value = true
  try {
    const product = await productApi.getProduct(route.params.id)
    form.value = {
      name: product.name,
      category_id: product.category_id,
      price: product.price,
      original_price: product.original_price,
      stock: product.stock,
      description: product.description,
      detail_html: product.detail_html,
      images: product.images || [],
      specs: product.specs || []
    }
  } catch (error) {
    ElMessage.error('获取商品信息失败')
    router.back()
  } finally {
    loading.value = false
  }
}

function addImage() {
  if (newImageUrl.value) {
    form.value.images.push({ url: newImageUrl.value, sort_order: form.value.images.length })
    newImageUrl.value = ''
  }
}

function removeImage(index) {
  form.value.images.splice(index, 1)
}

function addSpec() {
  form.value.specs.push({ name: '', value: '', price_adjustment: 0, stock: 0 })
}

function removeSpec(index) {
  form.value.specs.splice(index, 1)
}

async function handleSave() {
  try {
    await formRef.value.validate()
    
    saving.value = true
    
    if (isEdit.value) {
      await adminApi.updateProduct(route.params.id, form.value)
      ElMessage.success('保存成功')
    } else {
      await adminApi.createProduct(form.value)
      ElMessage.success('创建成功')
    }
    
    router.push('/admin/products')
  } catch (error) {
    if (error !== false) {
      ElMessage.error('保存失败')
    }
  } finally {
    saving.value = false
  }
}
</script>

<style lang="scss" scoped>
.product-edit-page {
  .page-header {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 20px;
    
    .page-title {
      margin: 0;
    }
  }
}

.form-card {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  max-width: 800px;
}

.images-editor {
  .image-item {
    display: inline-block;
    position: relative;
    margin-right: 12px;
    margin-bottom: 12px;
    
    img {
      width: 100px;
      height: 100px;
      object-fit: cover;
      border-radius: 4px;
    }
    
    .remove-btn {
      position: absolute;
      top: -8px;
      right: -8px;
    }
  }
  
  .image-add {
    display: flex;
    gap: 8px;
    margin-top: 8px;
  }
}

.specs-editor {
  .spec-item {
    display: flex;
    gap: 8px;
    margin-bottom: 8px;
    align-items: center;
  }
}
</style>
