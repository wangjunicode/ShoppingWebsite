<template>
  <div class="user-profile card">
    <h2 class="section-title">个人资料</h2>
    
    <el-form
      ref="profileFormRef"
      :model="profileForm"
      label-width="100px"
      style="max-width: 500px"
    >
      <el-form-item label="用户名">
        <el-input :value="userStore.user?.username" disabled />
      </el-form-item>
      
      <el-form-item label="邮箱">
        <el-input :value="userStore.user?.email" disabled />
      </el-form-item>
      
      <el-form-item label="昵称" prop="nickname">
        <el-input v-model="profileForm.nickname" />
      </el-form-item>
      
      <el-form-item label="头像">
        <div class="avatar-upload">
          <el-avatar :size="80" :src="profileForm.avatar || userStore.user?.avatar">
            {{ userStore.user?.nickname?.[0] }}
          </el-avatar>
          <el-input
            v-model="profileForm.avatar"
            placeholder="头像URL"
            style="margin-left: 16px; flex: 1;"
          />
        </div>
      </el-form-item>
      
      <el-form-item>
        <el-button type="primary" :loading="saving" @click="handleSaveProfile">
          保存修改
        </el-button>
      </el-form-item>
    </el-form>
    
    <el-divider />
    
    <h2 class="section-title">修改密码</h2>
    
    <el-form
      ref="passwordFormRef"
      :model="passwordForm"
      :rules="passwordRules"
      label-width="100px"
      style="max-width: 500px"
    >
      <el-form-item label="当前密码" prop="old_password">
        <el-input
          v-model="passwordForm.old_password"
          type="password"
          show-password
        />
      </el-form-item>
      
      <el-form-item label="新密码" prop="new_password">
        <el-input
          v-model="passwordForm.new_password"
          type="password"
          show-password
        />
      </el-form-item>
      
      <el-form-item label="确认密码" prop="confirm_password">
        <el-input
          v-model="passwordForm.confirm_password"
          type="password"
          show-password
        />
      </el-form-item>
      
      <el-form-item>
        <el-button type="primary" :loading="changingPassword" @click="handleChangePassword">
          修改密码
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

const profileFormRef = ref(null)
const passwordFormRef = ref(null)
const saving = ref(false)
const changingPassword = ref(false)

const profileForm = ref({
  nickname: '',
  avatar: ''
})

const passwordForm = ref({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== passwordForm.value.new_password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const passwordRules = {
  old_password: [
    { required: true, message: '请输入当前密码', trigger: 'blur' }
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 8, message: '密码至少8个字符', trigger: 'blur' }
  ],
  confirm_password: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ]
}

onMounted(() => {
  profileForm.value.nickname = userStore.user?.nickname || ''
  profileForm.value.avatar = userStore.user?.avatar || ''
})

async function handleSaveProfile() {
  saving.value = true
  try {
    await userStore.updateProfile(profileForm.value)
    ElMessage.success('保存成功')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

async function handleChangePassword() {
  try {
    await passwordFormRef.value.validate()
    
    changingPassword.value = true
    await userStore.updatePassword(passwordForm.value)
    
    ElMessage.success('密码修改成功')
    passwordForm.value = {
      old_password: '',
      new_password: '',
      confirm_password: ''
    }
  } catch (error) {
    if (error !== false) {
      ElMessage.error(error.response?.data?.detail || '修改失败')
    }
  } finally {
    changingPassword.value = false
  }
}
</script>

<style lang="scss" scoped>
.user-profile {
  .section-title {
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 24px;
  }
  
  .avatar-upload {
    display: flex;
    align-items: center;
  }
}
</style>
