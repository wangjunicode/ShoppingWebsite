<template>
  <div class="checkout-page">
    <div class="container">
      <h1 class="page-title">确认订单</h1>
      
      <!-- Address section -->
      <div class="section card">
        <h2 class="section-title">
          <el-icon><Location /></el-icon>
          收货地址
        </h2>
        
        <div v-if="addresses.length === 0" class="no-address">
          <p>暂无收货地址</p>
          <el-button type="primary" @click="showAddressDialog = true">添加地址</el-button>
        </div>
        
        <div v-else class="address-list">
          <div
            v-for="addr in addresses"
            :key="addr.id"
            :class="['address-item', { active: selectedAddressId === addr.id }]"
            @click="selectedAddressId = addr.id"
          >
            <div class="address-info">
              <span class="name">{{ addr.name }}</span>
              <span class="phone">{{ addr.phone }}</span>
              <el-tag v-if="addr.is_default" size="small">默认</el-tag>
            </div>
            <div class="address-detail">
              {{ addr.province }} {{ addr.city }} {{ addr.district }} {{ addr.detail }}
            </div>
          </div>
          <div class="address-item add-new" @click="showAddressDialog = true">
            <el-icon><Plus /></el-icon>
            <span>添加新地址</span>
          </div>
        </div>
      </div>
      
      <!-- Products section -->
      <div class="section card">
        <h2 class="section-title">
          <el-icon><Goods /></el-icon>
          商品清单
        </h2>
        
        <div class="product-list">
          <div v-for="item in orderItems" :key="item.product_id" class="product-item">
            <img :src="item.image || 'https://picsum.photos/seed/default/80/80'" class="product-image" />
            <div class="product-info">
              <h4>{{ item.name }}</h4>
              <p v-if="item.spec_name" class="spec">{{ item.spec_name }}</p>
            </div>
            <div class="product-price">¥{{ item.price.toFixed(2) }}</div>
            <div class="product-quantity">x{{ item.quantity }}</div>
            <div class="product-subtotal">¥{{ (item.price * item.quantity).toFixed(2) }}</div>
          </div>
        </div>
      </div>
      
      <!-- Summary -->
      <div class="summary card">
        <div class="summary-row">
          <span>商品金额</span>
          <span>¥{{ totalAmount.toFixed(2) }}</span>
        </div>
        <div class="summary-row">
          <span>运费</span>
          <span>¥0.00</span>
        </div>
        <div class="summary-row total">
          <span>应付金额</span>
          <span class="amount">¥{{ totalAmount.toFixed(2) }}</span>
        </div>
        
        <el-button
          type="danger"
          size="large"
          :loading="submitting"
          :disabled="!selectedAddressId || orderItems.length === 0"
          @click="handleSubmit"
        >
          提交订单
        </el-button>
      </div>
    </div>
    
    <!-- Address dialog -->
    <el-dialog v-model="showAddressDialog" title="添加收货地址" width="500px">
      <el-form ref="addressFormRef" :model="addressForm" :rules="addressRules" label-width="80px">
        <el-form-item label="收货人" prop="name">
          <el-input v-model="addressForm.name" placeholder="请输入收货人姓名" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="addressForm.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="所在地区" prop="province">
          <div style="display: flex; gap: 8px;">
            <el-input v-model="addressForm.province" placeholder="省" />
            <el-input v-model="addressForm.city" placeholder="市" />
            <el-input v-model="addressForm.district" placeholder="区/县" />
          </div>
        </el-form-item>
        <el-form-item label="详细地址" prop="detail">
          <el-input v-model="addressForm.detail" type="textarea" placeholder="请输入详细地址" />
        </el-form-item>
        <el-form-item label="设为默认">
          <el-switch v-model="addressForm.is_default" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddressDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSaveAddress">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { addressApi } from '@/api/address'
import { productApi } from '@/api/product'
import { orderApi } from '@/api/order'

const router = useRouter()

const addresses = ref([])
const selectedAddressId = ref(null)
const orderItems = ref([])
const submitting = ref(false)
const fromCart = ref(false)

const showAddressDialog = ref(false)
const addressFormRef = ref(null)
const addressForm = ref({
  name: '',
  phone: '',
  province: '',
  city: '',
  district: '',
  detail: '',
  is_default: false
})

const addressRules = {
  name: [{ required: true, message: '请输入收货人姓名', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机号', trigger: 'blur' }],
  province: [{ required: true, message: '请输入省份', trigger: 'blur' }],
  detail: [{ required: true, message: '请输入详细地址', trigger: 'blur' }]
}

const totalAmount = computed(() => {
  return orderItems.value.reduce((sum, item) => sum + item.price * item.quantity, 0)
})

onMounted(async () => {
  await fetchAddresses()
  await loadCheckoutItems()
})

async function fetchAddresses() {
  try {
    addresses.value = await addressApi.getAddresses()
    // Auto-select default address
    const defaultAddr = addresses.value.find(a => a.is_default)
    if (defaultAddr) {
      selectedAddressId.value = defaultAddr.id
    } else if (addresses.value.length > 0) {
      selectedAddressId.value = addresses.value[0].id
    }
  } catch (error) {
    console.error('Failed to fetch addresses:', error)
  }
}

async function loadCheckoutItems() {
  const itemsData = sessionStorage.getItem('checkoutItems')
  fromCart.value = sessionStorage.getItem('fromCart') === 'true'
  
  if (!itemsData) {
    ElMessage.error('请选择要购买的商品')
    router.push({ name: 'Cart' })
    return
  }
  
  const items = JSON.parse(itemsData)
  
  // Fetch product details for each item
  for (const item of items) {
    try {
      const product = await productApi.getProduct(item.product_id)
      let price = product.price
      let specName = null
      
      if (item.spec_id) {
        const spec = product.specs.find(s => s.id === item.spec_id)
        if (spec) {
          price += spec.price_adjustment
          specName = `${spec.name}: ${spec.value}`
        }
      }
      
      orderItems.value.push({
        product_id: item.product_id,
        spec_id: item.spec_id,
        name: product.name,
        spec_name: specName,
        price: price,
        quantity: item.quantity,
        image: product.images?.[0]?.url
      })
    } catch (error) {
      console.error('Failed to fetch product:', error)
    }
  }
}

async function handleSaveAddress() {
  try {
    await addressFormRef.value.validate()
    await addressApi.createAddress(addressForm.value)
    ElMessage.success('地址添加成功')
    showAddressDialog.value = false
    await fetchAddresses()
    
    // Reset form
    addressForm.value = {
      name: '',
      phone: '',
      province: '',
      city: '',
      district: '',
      detail: '',
      is_default: false
    }
  } catch (error) {
    if (error !== false) {
      ElMessage.error('添加失败')
    }
  }
}

async function handleSubmit() {
  if (!selectedAddressId.value) {
    ElMessage.warning('请选择收货地址')
    return
  }
  
  submitting.value = true
  try {
    const order = await orderApi.createOrder({
      address_id: selectedAddressId.value,
      items: orderItems.value.map(item => ({
        product_id: item.product_id,
        spec_id: item.spec_id,
        quantity: item.quantity
      })),
      from_cart: fromCart.value
    })
    
    // Clear session storage
    sessionStorage.removeItem('checkoutItems')
    sessionStorage.removeItem('fromCart')
    
    // Go to payment page
    router.push({ name: 'Pay', params: { orderId: order.id } })
  } catch (error) {
    ElMessage.error('订单创建失败')
  } finally {
    submitting.value = false
  }
}
</script>

<style lang="scss" scoped>
.checkout-page {
  padding-bottom: 40px;
}

.section {
  margin-bottom: 20px;
  
  .section-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 20px;
    padding-bottom: 12px;
    border-bottom: 1px solid #ebeef5;
  }
}

.no-address {
  text-align: center;
  padding: 40px;
  
  p {
    color: #909399;
    margin-bottom: 16px;
  }
}

.address-list {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  
  @media (max-width: 992px) {
    grid-template-columns: repeat(2, 1fr);
  }
  
  @media (max-width: 576px) {
    grid-template-columns: 1fr;
  }
}

.address-item {
  padding: 16px;
  border: 2px solid #ebeef5;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  
  &:hover {
    border-color: #409eff;
  }
  
  &.active {
    border-color: #409eff;
    background: #ecf5ff;
  }
  
  &.add-new {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #909399;
    min-height: 100px;
    
    .el-icon {
      font-size: 24px;
      margin-bottom: 8px;
    }
  }
  
  .address-info {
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
    font-size: 13px;
    line-height: 1.5;
  }
}

.product-list {
  .product-item {
    display: flex;
    align-items: center;
    padding: 16px 0;
    border-bottom: 1px solid #ebeef5;
    
    &:last-child {
      border-bottom: none;
    }
    
    .product-image {
      width: 80px;
      height: 80px;
      object-fit: cover;
      border-radius: 4px;
    }
    
    .product-info {
      flex: 1;
      margin-left: 16px;
      
      h4 {
        font-size: 14px;
        margin-bottom: 8px;
      }
      
      .spec {
        font-size: 12px;
        color: #909399;
      }
    }
    
    .product-price,
    .product-quantity,
    .product-subtotal {
      width: 100px;
      text-align: center;
    }
    
    .product-quantity {
      color: #909399;
    }
    
    .product-subtotal {
      font-weight: 600;
      color: #f56c6c;
    }
  }
}

.summary {
  text-align: right;
  
  .summary-row {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    margin-bottom: 12px;
    
    span:first-child {
      margin-right: 24px;
      color: #606266;
    }
    
    &.total {
      margin-top: 20px;
      padding-top: 20px;
      border-top: 1px solid #ebeef5;
      
      .amount {
        font-size: 24px;
        font-weight: 600;
        color: #f56c6c;
      }
    }
  }
  
  .el-button {
    margin-top: 20px;
    padding: 12px 48px;
  }
}
</style>
