import request from './request'

export const adminApi = {
  // Dashboard
  getDashboard() {
    return request.get('/admin/dashboard')
  },
  
  // Categories
  getCategories() {
    return request.get('/admin/categories')
  },
  
  createCategory(data) {
    return request.post('/admin/categories', data)
  },
  
  updateCategory(id, data) {
    return request.put(`/admin/categories/${id}`, data)
  },
  
  deleteCategory(id) {
    return request.delete(`/admin/categories/${id}`)
  },
  
  // Products
  getProducts(params) {
    return request.get('/admin/products', { params })
  },
  
  createProduct(data) {
    return request.post('/admin/products', data)
  },
  
  updateProduct(id, data) {
    return request.put(`/admin/products/${id}`, data)
  },
  
  deleteProduct(id) {
    return request.delete(`/admin/products/${id}`)
  },
  
  updateProductStatus(id, isOnSale) {
    return request.put(`/admin/products/${id}/status`, null, { params: { is_on_sale: isOnSale } })
  },
  
  // Orders
  getOrders(params) {
    return request.get('/admin/orders', { params })
  },
  
  shipOrder(id, data) {
    return request.put(`/admin/orders/${id}/ship`, data)
  },
  
  // Users
  getUsers(params) {
    return request.get('/admin/users', { params })
  },
  
  updateUserStatus(id, isActive) {
    return request.put(`/admin/users/${id}/status`, null, { params: { is_active: isActive } })
  },
  
  // Upload
  uploadFile(file) {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/admin/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}
