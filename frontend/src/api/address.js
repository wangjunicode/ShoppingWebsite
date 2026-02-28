import request from './request'

export const addressApi = {
  getAddresses() {
    return request.get('/addresses')
  },
  
  createAddress(data) {
    return request.post('/addresses', data)
  },
  
  updateAddress(id, data) {
    return request.put(`/addresses/${id}`, data)
  },
  
  deleteAddress(id) {
    return request.delete(`/addresses/${id}`)
  },
  
  setDefaultAddress(id) {
    return request.put(`/addresses/${id}/default`)
  }
}
