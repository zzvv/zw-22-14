import request from './request.js'

export function getDashboard() {
  return request.get('/dashboard')
}

export function getRevenueStats(params) {
  return request.get('/dashboard/revenue-stats', { params })
}

export function getTrainerStats(params) {
  return request.get('/dashboard/trainer-stats', { params })
}
