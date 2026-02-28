import request from './request'

export const productApi = {
  getCategories() {
    return request.get('/categories')
  },
  
  getProducts(params) {
    return request.get('/products', { params })
  },
  
  searchProducts(params) {
    return request.get('/products/search', { params })
  },
  
  getProduct(id) {
    return request.get(`/products/${id}`)
  }
}
