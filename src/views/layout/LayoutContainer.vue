<script setup>
import {
  Management,
  Promotion,
  UserFilled,
  User,
  Crop,
  EditPen,
  SwitchButton,
  CaretBottom
} from '@element-plus/icons-vue'
import avatar from '@/assets/default.png'
import { useUserStore } from '@/stores'
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
const userStore = useUserStore()
onMounted(() => {
  userStore.getUser()
})
const router = useRouter()
const handleCommand = async (key) => {
  if (key === 'logout') {
    await ElMessageBox.confirm('你确认要退出吗？', '温馨提示', {
      type: 'warning',
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      appendToBody: true
    })

    userStore.removeToken()
    userStore.setUser({})
    router.push('/login')
  } else {
    router.push(`/user/${key}`)
  }
}
</script>

<template>
  <div class="common-layout">
    <el-container>
      <el-container>
        <el-aside width="200px" style="background-color: #232323">
          <div class="div-image">
          </div>
          <el-menu
            active-text-color="#ffd04b"
            background-color="#232323"
            :default-active="$route.path"
            text-color="#fff"
            router

          >
            <el-menu-item index="/article/channel">
              <el-icon><Promotion /></el-icon>
              <span>文章分类</span>
            </el-menu-item>
            <el-menu-item index="/article/manage">
              <el-icon><Management /></el-icon>
              <span>文章管理</span>
            </el-menu-item>
            <el-sub-menu index="/user">
              <template #title>
                <el-icon><UserFilled /></el-icon>
                <span>个人中心</span>
              </template>
              <el-menu-item index="/user/profile">
                <el-icon><User /></el-icon>
                <span>基本资料</span>
              </el-menu-item>
              <el-menu-item index="/user/avatar">
                <el-icon><Crop /></el-icon>
                <span>更换头像</span>
              </el-menu-item>
              <el-menu-item index="/user/password">
                <el-icon><EditPen /></el-icon>
                <span>重置密码</span>
              </el-menu-item>
            </el-sub-menu>
          </el-menu>
        </el-aside>
        <el-container>
          <el-header>
            <div
              style="display: flex; justify-content: space-between; width: 100%"
            >
              <div>
                黑马程序员：<strong>{{
                  userStore.user.nickname || userStore.user.username
                }}</strong>
              </div>
              <el-dropdown placement="bottom-end" @command="handleCommand">
                <span class="el-dropdown__box">
                  <el-avatar :src="userStore.user.user_pic || avatar" />
                  <el-icon><CaretBottom /></el-icon>
                </span>

                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="profile" :icon="User"
                      >基本资料</el-dropdown-item
                    >
                    <el-dropdown-item command="avatar" :icon="Crop"
                      >更换头像</el-dropdown-item
                    >
                    <el-dropdown-item command="password" :icon="EditPen"
                      >重置密码</el-dropdown-item
                    >
                    <el-dropdown-item command="logout" :icon="SwitchButton"
                      >退出登录</el-dropdown-item
                    >
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </el-header>
          <el-main>
            <div>
              <!-- 路由配置：/home 对应 HomeComponent -->
              <router-view></router-view>
              <!-- 访问 /home 时，此处渲染 HomeComponent -->
            </div>
          </el-main>
          <el-footer>
            <template #default>
              <div style="display: flex; justify-content: center">
                <span>黑马程序员@copyright</span>
              </div>
            </template>
          </el-footer>
        </el-container>
      </el-container>
    </el-container>
  </div>
</template>

<style scoped>
.aside {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #232323;
}

.div-image {
  width: 200px;
  height: 80px;
  background-repeat: no-repeat;
  background-image: url('@/assets/logo.png');
  background-size: 100%;
  color: #232323;
}
</style>
