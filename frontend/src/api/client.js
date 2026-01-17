import axios from 'axios'

const client = axios.create({
  baseURL: '/',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const searchUsers = (query, size = 10, from = 0) =>
  client.get('/search', { params: { q: query, size, from } }).then(r => r.data)

export const getRecommendations = (userId, topN = 10) =>
  client.get(`/recommend/${userId}`, { params: { top_n: topN } }).then(r => r.data)

export const getGraph = (userId, depth = 1) =>
  client.get(`/graph/${userId}`, { params: { depth } }).then(r => r.data)

export const getUserProfile = (userId) =>
  client.get(`/user-profile/${userId}`).then(r => r.data)

export default client
