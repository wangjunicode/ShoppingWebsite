import request from './request'

export const orderApi = {
  createOrder(data) {
    return request.post('/orders', data)
  },
  
  getOrders(params) {
    return request.get('/orders', { params })
  },
  
  getOrder(id) {
    return request.get(`/orders/${id}`)
  },
  
  payOrder(id) {
    return request.post(`/orders/${id}/pay`)
  },
  
  cancelOrder(id) {
    return request.post(`/orders/${id}/cancel`)
  },
  
  confirmOrder(id) {
    return request.post(`/orders/${id}/confirm`)
  }
}
