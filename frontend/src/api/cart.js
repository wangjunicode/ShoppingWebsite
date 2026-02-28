import request from './request'

export const cartApi = {
  getCart() {
    return request.get('/cart')
  },
  
  addItem(data) {
    return request.post('/cart/items', data)
  },
  
  updateItem(itemId, data) {
    return request.put(`/cart/items/${itemId}`, data)
  },
  
  removeItem(itemId) {
    return request.delete(`/cart/items/${itemId}`)
  },
  
  mergeCart(data) {
    return request.post('/cart/merge', data)
  }
}
