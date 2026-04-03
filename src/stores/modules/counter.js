import { defineStore } from 'pinia'
import { ref } from 'vue'

// 用户模块 token setToken removeToken
export const useCounterStore = defineStore(
  'counter',
  () => {
    const counter = ref('')
    const setCounter = (newCounter) => {
      counter.value = newCounter
    }

    return {
      counter,
      setCounter
    }
  },
  {
    persist: true // 持久化
  }
)
