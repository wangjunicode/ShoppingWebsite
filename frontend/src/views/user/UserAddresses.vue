<template>
  <div class="user-addresses card">
    <div class="section-header">
      <h2 class="section-title">收货地址</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon>
        新增地址
      </el-button>
    </div>
    
    <div v-loading="loading">
      <div v-if="addresses.length === 0" class="empty-state">
        <el-icon><Location /></el-icon>
        <p>暂无收货地址</p>
      </div>
      
      <div v-else class="address-list">
        <div v-for="addr in addresses" :key="addr.id" class="address-item">
          <div class="address-content">
            <div class="address-header">
              <span class="name">{{ addr.name }}</span>
              <span class="phone">{{ addr.phone }}</span>
              <el-tag v-if="addr.is_default" size="small" type="success">默认</el-tag>
            </div>
            <div class="address-detail">
              {{ addr.province }} {{ addr.city }} {{ addr.district }} {{ addr.detail }}
            </div>
          </div>
          <div class="address-actions">
            <el-button text @click="handleEdit(addr)">编辑</el-button>
            <el-button text @click="handleSetDefault(addr)" :disabled="addr.is_default">
              设为默认
            </el-button>
            <el-button text type="danger" @click="handleDelete(addr.id)">删除</el-button>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Address dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="editingAddress ? '编辑地址' : '新增地址'"
      width="500px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="收货人" prop="name">
          <el-input v-model="form.name" placeholder="请输入收货人姓名" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="所在地区" prop="province">
          <div style="display: flex; gap: 8px;">
            <el-input v-model="form.province" placeholder="省" />
            <el-input v-model="form.city" placeholder="市" />
            <el-input v-model="form.district" placeholder="区/县" />
          </div>
        </el-form-item>
        <el-form-item label="详细地址" prop="detail">
          <el-input v-model="form.detail" type="textarea" placeholder="请输入详细地址" />
        </el-form-item>
        <el-form-item label="设为默认">
          <el-switch v-model="form.is_default" />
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
import { addressApi } from '@/api/address'

const loading = ref(false)
const addresses = ref([])
const dialogVisible = ref(false)
const editingAddress = ref(null)
const saving = ref(false)
const formRef = ref(null)

const form = ref({
  name: '',
  phone: '',
  province: '',
  city: '',
  district: '',
  detail: '',
  is_default: false
})

const rules = {
  name: [{ required: true, message: '请输入收货人姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机号', trigger: 'blur' }],
  province: [{ required: true, message: '请输入省份', trigger: 'blur' }],
  detail: [{ required: true, message: '请输入详细地址', trigger: 'blur' }]
}

onMounted(() => {
  fetchAddresses()
})

async function fetchAddresses() {
  loading.value = true
  try {
    addresses.value = await addressApi.getAddresses()
  } catch (error) {
    console.error('Failed to fetch addresses:', error)
  } finally {
    loading.value = false
  }
}

function resetForm() {
  form.value = {
    name: '',
    phone: '',
    province: '',
    city: '',
    district: '',
    detail: '',
    is_default: false
  }
}

function handleAdd() {
  editingAddress.value = null
  resetForm()
  dialogVisible.value = true
}

function handleEdit(addr) {
  editingAddress.value = addr
  form.value = { ...addr }
  dialogVisible.value = true
}

async function handleSave() {
  try {
    await formRef.value.validate()
    
    saving.value = true
    
    if (editingAddress.value) {
      await addressApi.updateAddress(editingAddress.value.id, form.value)
      ElMessage.success('保存成功')
    } else {
      await addressApi.createAddress(form.value)
      ElMessage.success('添加成功')
    }
    
    dialogVisible.value = false
    await fetchAddresses()
  } catch (error) {
    if (error !== false) {
      ElMessage.error('保存失败')
    }
  } finally {
    saving.value = false
  }
}

async function handleSetDefault(addr) {
  try {
    await addressApi.setDefaultAddress(addr.id)
    ElMessage.success('已设为默认地址')
    await fetchAddresses()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

async function handleDelete(id) {
  try {
    await ElMessageBox.confirm('确定要删除此地址吗？', '删除地址', {
      type: 'warning'
    })
    
    await addressApi.deleteAddress(id)
    ElMessage.success('删除成功')
    await fetchAddresses()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}
</script>

<style lang="scss" scoped>
.user-addresses {
  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
  }
  
  .section-title {
    font-size: 18px;
    font-weight: 600;
  }
}

.address-list {
  .address-item {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    padding: 16px;
    border: 1px solid #ebeef5;
    border-radius: 8px;
    margin-bottom: 12px;
    
    &:hover {
      border-color: #409eff;
    }
  }
  
  .address-content {
    flex: 1;
  }
  
  .address-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 8px;
    
    .name {
      font-weight: 600;
    }
    
    .phone {
      color: #606266;
    }
  }
  
  .address-detail {
    color: #606266;
    line-height: 1.5;
  }
  
  .address-actions {
    display: flex;
    gap: 8px;
  }
}
</style>
