<template>
  <div class="categories-page">
    <div class="page-header">
      <h1 class="page-title">分类管理</h1>
      <el-button type="primary" @click="handleAdd(null)">
        <el-icon><Plus /></el-icon>
        添加一级分类
      </el-button>
    </div>
    
    <el-table
      :data="categories"
      v-loading="loading"
      row-key="id"
      default-expand-all
      stripe
    >
      <el-table-column prop="name" label="分类名称" min-width="200" />
      <el-table-column prop="icon" label="图标" width="120">
        <template #default="{ row }">
          <el-icon v-if="row.icon" :size="20">
            <component :is="row.icon" />
          </el-icon>
        </template>
      </el-table-column>
      <el-table-column prop="sort_order" label="排序" width="100" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'">
            {{ row.is_active ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="250" fixed="right">
        <template #default="{ row }">
          <el-button text @click="handleEdit(row)">编辑</el-button>
          <el-button v-if="!row.parent_id" text type="primary" @click="handleAdd(row.id)">
            添加子分类
          </el-button>
          <el-button text type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <!-- Category dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingCategory ? '编辑分类' : '添加分类'"
      width="500px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="图标">
          <el-input v-model="form.icon" placeholder="Element Plus 图标名称" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort_order" :min="0" />
        </el-form-item>
        <el-form-item v-if="editingCategory" label="状态">
          <el-switch v-model="form.is_active" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const categories = ref([])
const dialogVisible = ref(false)
const editingCategory = ref(null)
const parentId = ref(null)
const saving = ref(false)
const formRef = ref(null)

const form = ref({
  name: '',
  icon: '',
  sort_order: 0,
  is_active: true
})

const rules = {
  name: [{ required: true, message: '请输入分类名称', trigger: 'blur' }]
}

onMounted(() => {
  fetchCategories()
})

async function fetchCategories() {
  loading.value = true
  try {
    categories.value = await adminApi.getCategories()
  } catch (error) {
    console.error('Failed to fetch categories:', error)
  } finally {
    loading.value = false
  }
}

function handleAdd(pid) {
  editingCategory.value = null
  parentId.value = pid
  form.value = {
    name: '',
    icon: '',
    sort_order: 0,
    is_active: true
  }
  dialogVisible.value = true
}

function handleEdit(category) {
  editingCategory.value = category
  parentId.value = category.parent_id
  form.value = {
    name: category.name,
    icon: category.icon || '',
    sort_order: category.sort_order,
    is_active: category.is_active
  }
  dialogVisible.value = true
}

async function handleSave() {
  try {
    await formRef.value.validate()
    
    saving.value = true
    
    if (editingCategory.value) {
      await adminApi.updateCategory(editingCategory.value.id, form.value)
      ElMessage.success('保存成功')
    } else {
      await adminApi.createCategory({
        ...form.value,
        parent_id: parentId.value
      })
      ElMessage.success('添加成功')
    }
    
    dialogVisible.value = false
    await fetchCategories()
  } catch (error) {
    if (error !== false) {
      ElMessage.error('保存失败')
    }
  } finally {
    saving.value = false
  }
}

async function handleDelete(id) {
  try {
    await ElMessageBox.confirm('确定要删除此分类吗？', '删除分类', {
      type: 'warning'
    })
    
    await adminApi.deleteCategory(id)
    ElMessage.success('删除成功')
    await fetchCategories()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.detail || '删除失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.categories-page {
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
</style>
